logs_tests = [
    # Cas 1 - FORTE : 5 échecs en 40 secondes depuis 10.0.0.5
    {"horodatage": "2026-12-03T10:00:00", "niveau": "WARNING", "source":
     "Security", "evenement": "4625", "utilisateur": "root", "message":
     "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:10", "niveau": "WARNING", "source":
     "Security", "evenement": "4625", "utilisateur": "root", "message":
     "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:20", "niveau": "WARNING", "source":
     "Security", "evenement": "4625", "utilisateur": "root", "message":
     "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:30", "niveau": "WARNING", "source":
     "Security", "evenement": "4625", "utilisateur": "root", "message":
     "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:40", "niveau": "WARNING", "source":
     "Security", "evenement": "4625", "utilisateur": "root", "message":
     "Échec de connexion", "connexion": ("10.0.0.5", "22")},

    # Cas 2 - FAIBLE : 5 échecs en 8 minutes depuis 192.168.1.15
    {"horodatage": "2026-12-03T11:00:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user1", "message":
      "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:02:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user1", "message":
      "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:04:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user1", "message":
      "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:06:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user1", "message":
      "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:08:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user1", "message":
      "Échec de connexion", "connexion": ("192.168.1.15", "22")},

    # Cas 3 - RIEN : 5 échecs étalés sur 40 minutes depuis 192.168.1.20
    {"horodatage": "2026-12-03T12:00:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user2", "message":
      "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:10:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user2", "message":
      "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:20:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user2", "message":
      "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:30:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user2", "message":
      "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:40:00", "niveau": "WARNING", "source":
      "Security", "evenement": "4625", "utilisateur": "user2", "message":
      "Échec de connexion", "connexion": ("192.168.1.20", "22")},

    # Cas 4 - IGNORÉ : connexion réussie (4624), ne compte pas comme un échec
    {"horodatage": "2026-12-03T13:00:00", "niveau": "INFO", "source":
      "Security", "evenement": "4624", "utilisateur": "admin", "message":
      "Connexion réussie", "connexion": ("192.168.1.10", "22")},
]
