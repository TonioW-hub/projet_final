"""Point d'entrée du projet : pilote l'ensemble du pipeline (modules 1 à 4).

Utilisation :
    python main.py                       # jeu de test fourni
    python main.py --test F1.txt F2.txt  # un ou plusieurs autres fichiers
    python main.py --pc                  # journaux du PC (menu interactif)
"""

import argparse
import sys
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path
from typing import Any

# ==========================
# IMPORTS MODULE 1
# ==========================

from module_1.recup_logs import export_pc_logs
from module_1.logs_1 import lire_plusieurs, choix_fichier
from module_1.parsing_modelisation import parsing_ligne

# ==========================
# IMPORTS MODULE 2
# ==========================

from module_2.filtrage import filtrer_logs
from module_2.normalisation import normalisation_logs
from module_2.analyse import analyser_structure

# ==========================
# IMPORTS MODULE 3
# ==========================

from module_3.gestion_des_ensembles import ip_error, operations_ensembles
from module_3.accumulation_dynamique import compter_occurrences
from module_3.accumulation_dynamique import afficher_compteurs
from module_3.flux_et_boucles import detecter_force_brute, afficher_resultats

# ==========================
# IMPORTS MODULE 4
# ==========================

from module_4.flexible_rule_engine import (
    apply_security_rules,
    detecter_erreurs,
    detecter_blacklists,
)
from module_4.audit import audit
from module_4.audit import nouveau_rapport

PROJECT_ROOT: Path = Path(__file__).resolve().parent
FICHIER_TEST: Path = PROJECT_ROOT / "tests" / "logs_test.txt"

LIBELLES_ENSEMBLES: dict[str, str] = {
    "intersection": "IP en erreur ET blacklistées (&)",
    "difference": "IP en erreur NON blacklistées (-)",
    "union": "Toutes les IP à surveiller (|)",
    "difference_symetrique": "IP dans un seul des deux ensembles (^)",
}


class SourceLogs:
    """Logs parsés, relus depuis les fichiers à chaque parcours.

    Un générateur ne se parcourt qu'une fois, or les modules 3 et 4 passent
    plusieurs fois sur les logs. À chaque `for log in source`, __iter__
    recrée la chaîne de générateurs : les fichiers sont relus ligne par
    ligne et ne sont jamais chargés entièrement en mémoire.
    """

    def __init__(self, chemins: Sequence[Path], filtrer: bool = False) -> None:
        self.chemins = chemins
        self.filtrer = filtrer  # applique en plus le filtre du module 2

    def __iter__(self) -> Iterator[dict[str, Any]]:
        # yield from (lire_plusieurs) -> parsing en dictionnaire (map)
        # -> suppression des lignes non parsées
        lignes = lire_plusieurs(self.chemins)
        logs = filter(None, map(parsing_ligne, lignes))
        if not self.filtrer:
            return logs
        return filter(lambda log: isinstance(log, dict), filtrer_logs(logs))


def lire_arguments(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Lit les options de la ligne de commande."""
    parser = argparse.ArgumentParser(
        description="Moteur d'analyse de journaux de logs (projet final).",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--test",
        nargs="*",
        type=Path,
        metavar="FICHIER",
        help=("analyse un ou plusieurs fichiers au format du projet "
              f"(par défaut : {FICHIER_TEST.relative_to(PROJECT_ROOT)}). "
              "Mode utilisé si aucune option n'est donnée."),
    )
    mode.add_argument(
        "--pc",
        action="store_true",
        help=("récupère les journaux du PC (admin/sudo conseillé) puis "
              "propose un menu pour choisir le fichier à traiter"),
    )
    args = parser.parse_args(argv)

    if not args.pc:
        args.test = args.test or [FICHIER_TEST]
        manquants = [str(c) for c in args.test if not c.is_file()]
        if manquants:
            parser.error(f"fichier introuvable : {', '.join(manquants)}")
    return args


def choisir_fichier_pc() -> list[Path] | None:
    """Récupère les journaux du PC et laisse l'utilisateur en choisir un."""
    print("\n========== RÉCUPÉRATION DES LOGS ==========")
    txt_files = list(export_pc_logs())
    if not txt_files:
        print("Aucun fichier disponible.")
        return None
    try:
        chemin = choix_fichier(txt_files)
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    return None if chemin is None else [Path(chemin)]


def traitement_modules_1_2(logs: Iterable[dict[str, Any]]) -> None:
    """Modules 1 et 2 : filtrage, normalisation et routage des logs."""
    print("\n========== MODULES 1 ET 2 : LECTURE, PARSING, FILTRAGE, "
          "NORMALISATION ==========")
    # Tout est paresseux : chaque log traverse la chaîne un par un
    logs_normalises = normalisation_logs(filtrer_logs(logs))

    print("\n========== ANALYSE DES STRUCTURES (match-case) ==========")
    nb_logs = 0
    for resultat in map(analyser_structure, logs_normalises):
        if resultat is not None:
            nb_logs += 1
            contenu = resultat.get("contenu")
            resume = contenu.get("resume") if isinstance(contenu, dict) \
                else contenu
            print(f"[{resultat['type']}] {resume}")
    print(f"\n{nb_logs} log(s) valide(s) après filtrage.")


def analyse_securite(logs: Iterable[dict[str, Any]]) -> None:
    """Modules 3 et 4 : ensembles, compteurs, force brute, moteur de règles.

    `logs` doit pouvoir être parcouru plusieurs fois (SourceLogs).
    """
    print("\n========== MODULE 3 : IP ET ENSEMBLES ==========")
    liste_ip = ip_error(logs)
    if liste_ip:
        for ip in sorted(liste_ip):
            print(f"Adresse IP ayant généré une erreur : {ip}")
    else:
        print("Aucune IP n'a généré d'erreur.")

    print()
    for operation, ips in operations_ensembles(liste_ip).items():
        print(f"{LIBELLES_ENSEMBLES[operation]} : "
              f"{sorted(ips) if ips else 'aucune'}")

    print("\n========== MODULE 3 : COMPTEURS ==========")
    afficher_compteurs(compter_occurrences(logs))

    print("\n========== MODULE 3 : DÉTECTION DE FORCE BRUTE ==========")
    afficher_resultats(detecter_force_brute(logs))

    print("\n========== MODULE 4 : MOTEUR DE RÈGLES ==========")
    # Les règles sont passées comme des fonctions (*args),
    # les logs et les réglages comme des arguments nommés (**kwargs)
    resultats_regles = apply_security_rules(
        detecter_erreurs,
        detecter_blacklists,
        detecter_force_brute,
        logs=logs,
        niveaux=["ERROR", "CRITICAL"],
        seuil=5,
    )

    # Affichage adapté au type de résultat de chaque règle
    for nom_regle, resultat in resultats_regles.items():
        print(f"\n[Règle : {nom_regle}]")
        match resultat:
            case list():
                print(f"  {len(resultat)} log(s) trouvé(s)")
                for log in resultat:
                    print(f"  - {log.get('horodatage')} | {log.get('niveau')}"
                          f" | {log.get('message')}")
            case set() | frozenset():
                print(f"  {sorted(resultat) if resultat else 'aucune IP'}")
            case dict():
                afficher_resultats(resultat)
            case _:
                print(f"  {resultat}")


def main(argv: Sequence[str] | None = None) -> int:
    """Lance le pipeline complet et renvoie le code de sortie."""
    args = lire_arguments(argv)
    nouveau_rapport()

    if args.pc:
        chemins = choisir_fichier_pc()
        if chemins is None:
            print("Arrêt du programme.")
            return 1
    else:
        chemins = args.test

    print("\nFichier(s) analysé(s) :")
    for chemin in chemins:
        print(f"  - {chemin}")

    traitement_modules_1_2(SourceLogs(chemins))
    # Seuls les logs valides (filtrés par le module 2) sont analysés
    analyse_securite(SourceLogs(chemins, filtrer=True))

    # audit des variables globales de main.py
    audit(globals(), "variables globales de main.py")

    print("\n========== FIN DU TRAITEMENT ==========")
    return 0


if __name__ == "__main__":
    sys.exit(main())
