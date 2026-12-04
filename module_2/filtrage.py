logs = [
    {
        "timestamp": "2026-12-03T08:15:00",
        "level": "INFO",
        "source": "System",
        "event": "6005",
        "user_id": "admin",
        "source_ip": "192.168.1.10",
        "port": 443,
        "payload": "Démarrage du système",
        "metadata": ("192.168.1.10", 443, "TCP")
    },
    {
        "timestamp": "2026-12-03T08:20:00",
        "level": "ERROR",
        "source": "Security",
        "event": "4625",
        "user_id": "user1",
        "source_ip": "192.168.1.15",
        "port": 22,
        "payload": "Échec de connexion",
        "metadata": ("192.168.1.15", 22, "TCP")
    },
    {
        "timestamp": "2026-12-03T08:25:00",
        "level": "WARNING",
        "source": "Application",
        "event": "1001",
        "user_id": "user2",
        "source_ip": "192.168.1.20",
        "port": None,
        "payload": "Application ayant rencontré un problème",
        "metadata": ("192.168.1.20", None, None)
    },
    {
        "timestamp": "2026-12-03T08:30:00",
        "level": "CRITICAL",
        "source": "Security",
        "event": "4625",
        "user_id": "admin",
        "source_ip": "10.0.0.5",
        "port": 3389,
        "payload": "Multiples tentatives de connexion échouées",
        "metadata": ("10.0.0.5", 3389, "TCP")
    },
    {
        "timestamp": "2026-12-03T08:35:00",
        "level": "INFO",
        "source": "System",
        "event": "6006",
        "user_id": None,
        "source_ip": None,
        "port": None,
        "payload": "Arrêt du système",
        "metadata": (None, None, None)
    },
    {
        "timestamp": "2026-12-03T08:40:00",
        "level": "ERROR",
        "source": "Security",
        "event": "4771",
        "user_id": "user3",
        "source_ip": "10.0.0.5",
        "port": 88,
        "payload": "Échec d'authentification Kerberos",
        "metadata": ("10.0.0.5", 88, "TCP")
    },
    {
        "timestamp": "",
        "level": "ERROR",
        "source": "Application",
        "event": "1002",
        "user_id": "user4",
        "source_ip": "192.168.1.30",
        "port": 80,
        "payload": "Erreur applicative",
        "metadata": ("192.168.1.30", 80, "TCP")
    },
    {
        "timestamp": "2026-12-03T08:50:00",
        "level": "UNKNOWN",
        "source": "System",
        "event": "9999",
        "user_id": "user5",
        "source_ip": "192.168.1.40",
        "port": 443,
        "payload": "Événement inconnu",
        "metadata": ("192.168.1.40", 443, "TCP")
    },
    {
        "timestamp": "2026-12-03T08:55:00",
        "level": "WARNING",
        "source": "Security",
        "event": "4776",
        "user_id": "",
        "source_ip": "",
        "port": None,
        "payload": "Vérification des identifiants échouée",
        "metadata": (None, None, None)
    }
]

#ici nos données de tests sont une liste de dictionnaires de log pour simplifier les tests

#données d'entree sont un itérateur de log dans le projet final 

date_valide = lambda log: bool(log.get("timestamp"))
level_valide = lambda log: log.get("level") in ["ERROR", "INFO", "WARNING", "CRITICAL"]
source_ip_valide = lambda log: log.get("source_ip")
user_id_valide = lambda log: log.get("user_id")

log_valide = filter( lambda log: date_valide(log) and level_valide(log) and source_ip_valide(log) and user_id_valide(log), logs)
