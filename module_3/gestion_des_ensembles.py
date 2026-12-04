import random

from module_2.analyse import analyser_structure
from module_2.filtrage import filtrer_logs
from module_2.normalisation import normalisation_logs

BLACKLIST: frozenset[str] = frozenset({"192.168.1.15", "10.0.0.5", "203.0.113.66"})


def ip_error(logs, graine: int = 42):
    """Renvoie l'ensemble des IP uniques ayant généré une erreur.

    Les erreurs sans IP reçoivent une IP fictive (plage RFC 5737).
    """
    rng = random.Random(graine)
    ip_erreurs: set[str] = set()

    # On parcourt les logs filtrés et normalisés pour détecter les erreurs
    for log in normalisation_logs(filtrer_logs(logs)):
        structure = analyser_structure(log)
        if structure is None or structure["type"] != "erreur":
            continue
        ip = structure["contenu"].get("connexion", (None, None))[0]
        if ip is None:
            ip = f"203.0.113.{rng.randint(1, 254)}"
        ip_erreurs.add(ip)

    return ip_erreurs


# Fonctions pour effectuer des opérations sur les ensembles d'IP
def operations_ensembles(ip_actives: set[str], blacklist: frozenset[str] = BLACKLIST) -> dict:
    return {
        "union": ip_actives | blacklist,
        "intersection": ip_actives & blacklist,
        "difference": ip_actives - blacklist,
        "difference_symetrique": ip_actives ^ blacklist,
    }