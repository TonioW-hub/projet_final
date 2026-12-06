
# données d'entree sont un itérateur de log dans le projet final

date_valide = lambda log: bool(log.get("horodatage"))
niveau_valide = lambda log: log.get("niveau") in ["ERROR", "INFO", "WARNING",
                                                  "CRITICAL"]
source_valide = lambda log: log.get("source")
user_id_valide = lambda log: log.get("utilisateur")


def filtrer_logs(logs):
    return filter(
        lambda log: (isinstance(log, (str, tuple)) and bool(log))
        or (isinstance(log, dict) and date_valide(log)
            and niveau_valide(log) and source_valide(log)),
        logs
    )
