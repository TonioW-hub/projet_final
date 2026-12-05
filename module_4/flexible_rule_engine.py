def detecter_erreurs(logs):
    erreurs = []
    for log in logs:
        if log.get("niveau")=="ERROR" or log.get("niveau")=="CRITICAL":
            erreurs.append(log)
    return erreurs

def apply_security_rules(*args,**kwargs):
    logs = kwargs["logs"]
    for rule in args:
        resultat=rule(logs)
        if resultat:
            print(f"Security rule {rule.__name__} triggered for log: {resultat}")

if __name__ == "__main__":
    logs_test = [
        {"niveau": "ERROR", "message": "disque plein"},
        {"niveau": "INFO", "message": "démarrage"},
        {"niveau": "CRITICAL", "message": "crash"},
    ]
    
    apply_security_rules(detecter_erreurs, logs=logs_test, seuil=5)

