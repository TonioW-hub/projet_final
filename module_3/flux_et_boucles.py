from collections import defaultdict
from datetime import datetime, timedelta


def detecter_force_brute(
    logs,
    seuil=5,
    fenetre_courte=timedelta(minutes=1),
    fenetre_longue=timedelta(minutes=10),
    **kwargs,
):
    """Classe chaque IP selon le temps qu'elle met à faire `seuil` échecs."""

    # On regroupe les dates d'échec (4625) par IP
    echecs = defaultdict(list)
    for log in logs:
        if log is None or log.get("evenement") != "4625":
            continue
        connexion = log.get("connexion")
        if not connexion or connexion[0] is None:
            continue
        horodatage = (log.get("horodatage") or "").replace("Z", "+00:00")
        try:
            date = datetime.fromisoformat(horodatage)
        except ValueError:
            print(f"[!] Horodatage invalide ignoré : {log.get('horodatage')}")
            continue
        else:
            echecs[connexion[0]].append(date)

    # Pour chaque IP, on fait glisser une fenêtre de `seuil` échecs
    resultats = {}
    for ip, dates in echecs.items():
        dates.sort()
        niveau = "aucune"
        i = 0
        while i + seuil <= len(dates):
            duree = dates[i + seuil - 1] - dates[i]
            if duree <= fenetre_courte:
                niveau = "forte"
                # attaque confirmée, inutile d'aller plus loin
                break
            if duree <= fenetre_longue:
                niveau = "faible"
            i += 1
        else:
            print(f"[+] {ip} : analyse complète, "
                  "pas d'attaque rapide détectée")
        resultats[ip] = niveau
    return resultats


def afficher_resultats(resultats):
    for ip, niveau in resultats.items():
        match niveau:
            case "forte":
                print(f"[!!] {ip} : force brute probable")
            case "faible":
                print(f"[!]  {ip} : faible suspicion de force brute")
            case _:
                print(f"[ok] {ip} : rien à signaler")
