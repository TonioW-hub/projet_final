# Analyser les structures pour router les logs selon leur format


def analyser_structure(element):
    match element:
        # Cas 1 : ligne brute
        case str() as ligne:
            return {
                "type": "log_brut",
                "contenu": ligne
            }
        # Cas 2 bis : erreur avec un code dans le payload JSON
        case {"niveau": "ERROR" | "CRITICAL",
              "payload": {"code": code}} as log:
            return {
                "type": "erreur",
                "contenu": log,
                "code": code
            }
        # Cas 2 : dictionnaire contenant une erreur
        case {"niveau": "ERROR" | "CRITICAL", "evenement": evenement} as log:
            return {
                "type": "erreur",
                "contenu": log,
                "evenement": evenement
            }
        # Cas 3 : dictionnaire contenant une connexion
        case {"connexion": (ip, port, protocole)} as log if (
            ip is not None or port is not None
        ):
            return {
                "type": "connexion",
                "contenu": log,
                "ip": ip,
                "port": port
            }
        # Cas 4 : dictionnaire classique
        case dict() as log:
            return {
                "type": "log_structure",
                "contenu": log
            }
        # Cas 5 : tuple seul
        case (ip, port, protocole):
            return {
                "type": "connexion",
                "ip": ip,
                "port": port,
                "protocole": protocole,
                "contenu": element
            }
        # Cas 6 : format non reconnu
        case _:
            return None
