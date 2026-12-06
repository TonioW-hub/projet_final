# fonction qui gère nettoyage des données et normalisation pour un log


def normalisation(log):
    if isinstance(log, str):
        return log.strip()
    if isinstance(log, tuple):
        return tuple(v.strip() if isinstance(v, str) else v for v in log)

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
    # Nouvelle colonne en f-string qui résume les infos importantes du log
    log_nouveau["resume"] = (
        f"{log_nouveau.get('horodatage', '')}"
        f" - {log_nouveau.get('niveau', '')}"
        f" - {log_nouveau.get('source', '')}"
        f" - {log_nouveau.get('evenement', '')}"
        f" - {log_nouveau.get('utilisateur', '')}"
        f" - {log_nouveau.get('connexion', '')}"
        f" - {log_nouveau.get('message', '')}"
    )
    return log_nouveau


# nettoyage des données et normalisation pour l'itérateur de log
def normalisation_logs(logs):
    logs_normalises = map(normalisation, logs)
    return logs_normalises
