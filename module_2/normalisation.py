# fonction qui gère nettoyage des données et normalisation pour un log


def normalisation(log):
    log_nouveau = log.copy()
    # Nettoyage des données ; on supprime les espaces et on met en minuscule
    # pour tous les champs string
    for key in log_nouveau:
        if isinstance(log_nouveau[key], str):
            if key == "niveau":
                log_nouveau[key] = log_nouveau[key].strip().upper()
            else:
                if key != "horodatage":
                    log_nouveau[key] = log_nouveau[key].strip().lower()
    # Nouvelle colonne en f-string qui résume les info importantes du string
    # (à modifier une fois que module 1 sera fini et qu'on aura les données à
    # mettre dans le résumé)
    log_nouveau["resume"] = f"{log_nouveau.get('horodatage', '')} - {log_nouveau.get('niveau', '')} - {log_nouveau.get('source', '')} - {log_nouveau.get('evenement', '')} - {log_nouveau.get('utilisateur', '')} - {log_nouveau.get('connexion', '')} - {log_nouveau.get('message', '')}"
    return log_nouveau


# nettoyage des données et normalisation pour l'itérateur de log
def normalisation_logs(logs):
    logs_normalises = map(normalisation, logs)
    return logs_normalises
