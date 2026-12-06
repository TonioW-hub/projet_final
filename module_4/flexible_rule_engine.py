from module_3.flux_et_boucles import detecter_force_brute
from module_3.gestion_des_ensembles import BLACKLIST
from module_4.audit import audit


def detecter_blacklists(logs, **kwargs):
    resultat = set()
    for log in logs:
        connexion = log.get("connexion")
        if connexion is None or connexion[0] is None:
            continue
        if connexion[0] in BLACKLIST:
            resultat.add(connexion[0])
    return resultat


def detecter_erreurs(logs, **kwargs):
    erreurs = []
    niveaux = kwargs.get("niveaux", ["ERROR", "CRITICAL"])
    for log in logs:
        if log.get("niveau") in niveaux:
            erreurs.append(log)
    return erreurs


def apply_security_rules(*args, **kwargs):
    try:
        logs = kwargs.pop("logs")
    except KeyError as e:
        print(f"Erreur lors de l'application des règles de sécurité : {e}")
        return {}
    final_result = {}
    for rule in args:
        resultat = rule(logs, **kwargs)
        final_result[rule.__name__] = resultat
    audit(locals(), "variables locales de apply_security_rules")
    return final_result


if __name__ == "__main__":
    from donnees_test import logs_tests
    result = apply_security_rules(
        detecter_erreurs,
        detecter_blacklists,
        detecter_force_brute,
        logs=logs_tests,
        niveaux=["ERROR"],
        seuil=3,
    )
    print(result)
