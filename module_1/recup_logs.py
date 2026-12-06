"""Module 1 - Ingestion : récupération des journaux du PC au format .txt.

- Windows : export des journaux via wevtutil dans un dossier temporaire
            (supprimé automatiquement), puis conversion en .txt ;
- Linux   : sortie de journalctl convertie directement en .txt, et copie
            des fichiers texte de /var/log (auth.log, syslog, messages...).

Seuls des fichiers .txt sont produits dans data/, un événement par ligne :

    horodatage | niveau | source | événement | utilisateur | ip | port | msg
"""

import json
import platform
import shutil
import subprocess
import tempfile
from collections.abc import Iterable, Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from evtx import PyEvtxParser

# Racine du projet = dossier parent de module_1/
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
DATA_DIR: Path = PROJECT_ROOT / "data"

# --- Windows : journaux exportés et requêtes XPath associées ---------------
# Événements des 7 derniers jours (604 800 000 ms)
LAST_7_DAYS_QUERY: str = (
    "*[System[TimeCreated[timediff(@SystemTime) <= 604800000]]]"
)
WINDOWS_CHANNELS: dict[str, str] = {
    # Connexions réussies (4624) et échouées (4625) - admin requis
    "Security": "*[System[(EventID=4624 or EventID=4625)]]",
    "System": LAST_7_DAYS_QUERY,
    "Application": LAST_7_DAYS_QUERY,
}

# --- Linux : fichiers texte classiques (selon la distribution) -------------
LINUX_TEXT_LOGS: tuple[str, ...] = (
    "/var/log/auth.log",  # Debian, Ubuntu, Kali : authentifications
    "/var/log/secure",  # Fedora, RHEL : authentifications
    "/var/log/syslog",  # Debian, Ubuntu : journal système
    "/var/log/messages",  # Gentoo, Fedora : journal système
)

# --- Correspondance des niveaux de sévérité --------------------------------
# Windows : 1 Critique, 2 Erreur, 3 Avertissement, 0/4/5 Information
WINDOWS_LEVELS: dict[int, str] = {1: "CRITICAL", 2: "ERROR", 3: "WARNING"}
# Linux (syslog) : 0-2 critique, 3 erreur, 4 avertissement, 5-7 information
JOURNALD_LEVELS: dict[int, str] = {
    0: "CRITICAL", 1: "CRITICAL", 2: "CRITICAL", 3: "ERROR", 4: "WARNING",
}
# Événements Windows de sécurité considérés comme suspects
WINDOWS_FAILURE_EVENTS: frozenset[int] = frozenset({4625, 4771, 4776})
SECURITY_PROVIDER: str = "Microsoft-Windows-Security-Auditing"

SEPARATOR: str = " | "
MAX_MESSAGE_LENGTH: int = 300


class LogExportError(RuntimeError):
    """Levée lorsque la récupération d'un journal échoue."""


# ===========================================================================
# Mise en forme des lignes
# ===========================================================================
def _clean(value: Any) -> str:
    """Rend une valeur sûre pour une ligne texte ('-' si vide, sans '|')."""
    if value is None or value == "":
        return "-"
    text = str(value).replace("|", "/").replace("\r", " ").replace("\n", " ")
    return text.strip()


def format_line(
    timestamp: str, level: str, source: str, event: Any,
    user: Any, ip: Any, port: Any, message: Any,
) -> str:
    """Construit une ligne texte normalisée à partir des champs."""
    message = _clean(message)[:MAX_MESSAGE_LENGTH]
    fields = (timestamp, level, source, event, user, ip, port, message)
    return SEPARATOR.join(map(_clean, fields))


def write_txt(lines: Iterable[str], destination: Path) -> Path:
    """Écrit les lignes une par une dans un .txt (rien gardé en mémoire)."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as output:
        for line in lines:
            output.write(line + "\n")
    return destination


# ===========================================================================
# Windows
# ===========================================================================
def _windows_event_id(system: dict[str, Any]) -> int | None:
    """L'EventID est soit un entier, soit un dictionnaire {'#text': ...}."""
    match system.get("EventID"):
        case int() as event_id:
            return event_id
        case {"#text": value}:
            return int(value)
        case _:
            return None


def iter_evtx_lines(path: Path, source: str) -> Iterator[str]:
    """Générateur : transforme chaque événement d'un .evtx en ligne texte."""
    with path.open("rb") as file:  # fichier fermé dès la fin de la lecture
        for record in PyEvtxParser(file).records_json():
            try:
                event = json.loads(record["data"]).get("Event", {})
            except (KeyError, json.JSONDecodeError):
                continue  # enregistrement corrompu : on passe au suivant

            system = event.get("System", {})
            event_id = _windows_event_id(system)
            try:
                level = WINDOWS_LEVELS.get(int(system.get("Level", 4)), "INFO")
            except (TypeError, ValueError):
                level = "INFO"
            provider = (
                system.get("Provider", {})
                .get("#attributes", {})
                .get("Name")
            )
            # Windows marque les échecs de connexion comme "information"
            if (
                provider == SECURITY_PROVIDER
                and event_id in WINDOWS_FAILURE_EVENTS
            ):
                level = "WARNING"

            data = event.get("EventData")
            data = data if isinstance(data, dict) else {}
            details = " ".join(
                f"{key}={value}" for key, value in data.items()
                if not isinstance(value, (dict, list))
            )

            yield format_line(
                # précision : la seconde
                timestamp=record["timestamp"][:19] + "Z",
                level=level,
                source=source,
                event=event_id,
                user=data.get("TargetUserName"),
                ip=data.get("IpAddress"),
                port=data.get("IpPort"),
                message=f"{provider} {details}",
            )


def windows_log_to_txt(channel: str, query: str) -> Path:
    """Exporte un journal Windows dans un dossier temporaire puis le convertit.

    Le .evtx n'existe que le temps de la conversion : seul le .txt reste.
    Nécessite un terminal lancé en administrateur pour le journal 'Security'.
    """
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        evtx_file = Path(tmp) / f"{channel}.evtx"
        # Liste d'arguments, sans shell=True : aucune injection de commande
        command = ["wevtutil", "epl", channel, str(evtx_file), f"/q:{query}"]
        try:
            subprocess.run(
                command, check=True, capture_output=True,
                text=True, errors="replace",
            )
        except FileNotFoundError as exc:
            raise LogExportError("Commande 'wevtutil' introuvable.") from exc
        except subprocess.CalledProcessError as exc:
            raise LogExportError(
                f"échec de wevtutil (terminal lancé en administrateur ?) : "
                f"{exc.stderr.strip()}"
            ) from exc

        return write_txt(
            iter_evtx_lines(evtx_file, channel), DATA_DIR / f"{channel}.txt"
        )


def windows_logs_to_txt() -> list[Path]:
    """Récupère Security, System et Application ; un échec est ignoré."""
    files: list[Path] = []
    for channel, query in WINDOWS_CHANNELS.items():
        try:
            files.append(windows_log_to_txt(channel, query))
            print(f"[+] {channel} -> {channel}.txt")
        except LogExportError as exc:
            print(f"[!] {channel} ignoré : {exc}")
    return files


# ===========================================================================
# Linux
# ===========================================================================

def iter_journald_lines(raw_lines: Iterable[str]) -> Iterator[str]:
    """Générateur : transforme chaque événement JSON de journald en ligne."""
    for raw in raw_lines:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue

        # __REALTIME_TIMESTAMP = microsecondes depuis le 01/01/1970
        micros = int(data.get("__REALTIME_TIMESTAMP", 0))
        timestamp = datetime.fromtimestamp(
            micros / 1_000_000, tz=timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            level = JOURNALD_LEVELS.get(int(data.get("PRIORITY", 6)), "INFO")
        except (TypeError, ValueError):
            level = "INFO"
        message = data.get("MESSAGE", "")
        if isinstance(message, list):  # message binaire : liste d'octets
            message = bytes(message).decode("utf-8", errors="replace")

        yield format_line(
            timestamp=timestamp,
            level=level,
            source=data.get("_HOSTNAME", "linux"),
            event=data.get("SYSLOG_IDENTIFIER"),
            # l'utilisateur est dans le message : extrait au parsing
            user=None,
            ip=None,
            port=None,
            message=message,
        )


def journald_to_txt(days: int = 7) -> Path:
    """Convertit la sortie de journalctl en .txt, sans fichier brut.

    Sans sudo, seuls les journaux de l'utilisateur sont visibles.
    """
    command = [
        "journalctl", "--since", f"{days} days ago",
        "--output", "json", "--no-pager",
    ]
    try:
        with subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding="utf-8", errors="replace",
        ) as process:
            destination = write_txt(
                iter_journald_lines(process.stdout), DATA_DIR / "journal.txt"
            )
    except FileNotFoundError as exc:
        raise LogExportError("Commande 'journalctl' introuvable.") from exc

    if process.returncode != 0:
        raise LogExportError(
            f"journalctl a échoué (code {process.returncode})"
        )
    return destination


def copy_text_logs(candidates: Iterable[str] = LINUX_TEXT_LOGS) -> list[Path]:
    """Copie en .txt les fichiers texte de /var/log qui existent."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []
    for source in map(Path, candidates):
        if not source.is_file():
            continue
        destination = DATA_DIR / f"{source.name}.txt"
        try:
            shutil.copyfile(source, destination)  # copie par blocs, pas en RAM
        except PermissionError:
            print(f"[!] {source} ignoré : permission refusée "
                  "(lancer avec sudo ?)")
            continue
        copied.append(destination)
        print(f"[+] {source} -> {destination.name}")
    return copied


def linux_logs_to_txt() -> list[Path]:
    """journald si disponible, plus les fichiers texte de /var/log."""
    files: list[Path] = []
    if shutil.which("journalctl"):
        try:
            files.append(journald_to_txt())
            print("[+] journald -> journal.txt")
        except LogExportError as exc:
            print(f"[!] journald ignoré : {exc}")
    files.extend(copy_text_logs())
    return files


def export_pc_logs() -> list[Path]:
    """Récupère les journaux du PC en .txt selon le système d'exploitation."""
    match platform.system():
        case "Windows":
            return windows_logs_to_txt()
        case "Linux":
            return linux_logs_to_txt()
        case other:
            print(f"[!] Système non pris en charge : {other}")
            return []
