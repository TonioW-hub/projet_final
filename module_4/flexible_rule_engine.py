def detecter_erreurs(logs):
    erreurs = []
    for log in logs:
        if log.get("niveau")=="ERROR" or log.get("niveau")=="CRITICAL":
            erreurs.append(log)
    return erreurs

def apply_security_rules(*args,**kwargs):
    logs = kwargs["logs"]
    final_result ={}
    for rule in args:
        resultat=rule(logs)
        if resultat:
            final_result[rule.__name__] = resultat
    return final_result

if __name__ == "__main__":
    logs_test = [
        {"niveau": "ERROR", "message": "disque plein"},
        {"niveau": "INFO", "message": "démarrage"},
        {"niveau": "CRITICAL", "message": "crash"},
    ]
    
    result = apply_security_rules(detecter_erreurs, logs=logs_test, seuil=5)
    print(result)

