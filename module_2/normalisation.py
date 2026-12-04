#fonction qui gère nettoyage des données et normalisation pour un log

def normalisation(log):
    log_nouveau = log.copy() 
    # Nettoyage des données ; on supprime les espaces et on met en minuscule pour tous les champs string
    for key in log:
        if isinstance(log[key], str) and log[key] == "level":
            log[key] = log[key].strip().upper()
        if isinstance(log[key], str) and log[key] != "level":
            log[key] = log[key].strip().lower()
    #Nouvelle colonne en f-string qui résume les info importantes du string (à modifier une fois que module 1 sera fini et qu'on aura les données à mettre dans le résumé)
    log["resume"] = f"{log.get('timestamp', '')} - {log.get('level', '')} - {log.get('source', '')} - {log.get('event', '')} - {log.get('user_id', '')} - {log.get('source_ip', '')} - {log.get('port', '')} - {log.get('payload', '')}"
    return log_nouveau

#nettoyage des données et normalisation pour l'itérateur de log
def normalisation_logs(logs):
    logs_normalises = list(map(normalisation, logs))
    return logs_normalises