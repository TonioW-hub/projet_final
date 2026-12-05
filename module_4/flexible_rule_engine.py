def detecter_erreurs(logs, **kwargs):
    erreurs = []
    niveaux = kwargs.get("niveaux", ["ERROR", "CRITICAL"])
    for log in logs:
        if log.get("niveau") in niveaux:
            erreurs.append(log)
    return erreurs

def apply_security_rules(*args,**kwargs):
    logs = kwargs.pop("logs")
    final_result ={}
    for rule in args:
        resultat=rule(logs, **kwargs)
        final_result[rule.__name__] = resultat
    return final_result

if __name__ == "__main__":
    logs_test = [
        {"niveau": "ERROR", "message": "disque plein"},
        {"niveau": "INFO", "message": "démarrage"},
        {"niveau": "CRITICAL", "message": "crash"},
    ]
    
    result = apply_security_rules(detecter_erreurs, logs=logs_test, niveaux=["CRITICAL"])
    print(result)

