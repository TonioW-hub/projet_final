#Analyser les structures pour router les logs selon leur format
def analyser_structure(element):
    match element:

        # Cas 1 : ligne de log brute
        case str() as ligne:
            return {
                "type": "log_brut",
                "contenu": ligne
            }

        # Cas 2 : dictionnaire contenant un log
        case {"level": "ERROR", "event": event} as log:
            return {
                "type": "erreur",
                "contenu": log,
                "evenement": event
            }

        case dict() as log:
            return {
                "type": "log_structure",
                "contenu": log
            }

        # Cas 3 : tuple contenant des informations de connexion
        case (ip, port, protocole):
            return {
                "type": "connexion",
                "ip": ip,
                "port": port,
                "protocole": protocole
            }

        # Cas 4 : format non reconnu
        case _:
            return None