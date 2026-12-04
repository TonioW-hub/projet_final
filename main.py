
import sys
sys.dont_write_bytecode = True

from module_1.recup_logs import export_pc_logs
from module_1.logs_1 import choixFichier

txt_files = list(export_pc_logs())

# Importation des fonctions du module 2
from module_2.filtrage import filtrer_logs
from module_2.normalisation import normalisation_logs
from module_2.analyse import analyser_structure

# Importation de la fonction du module 3
from module_3.gestion_des_ensembles import ip_error
from module_3.accumulation_dynamique import compter_occurrences, afficher_compteurs
from module_3.flux_et_boucles import detecter_force_brute, afficher_resultats



logs_tests = [
    # Cas 1 - FORTE : 5 échecs en 40 secondes depuis 10.0.0.5
    {"horodatage": "2026-12-03T10:00:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "root", "message": "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:10", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "root", "message": "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:20", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "root", "message": "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:30", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "root", "message": "Échec de connexion", "connexion": ("10.0.0.5", "22")},
    {"horodatage": "2026-12-03T10:00:40", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "root", "message": "Échec de connexion", "connexion": ("10.0.0.5", "22")},

    # Cas 2 - FAIBLE : 5 échecs en 8 minutes depuis 192.168.1.15
    {"horodatage": "2026-12-03T11:00:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user1", "message": "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:02:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user1", "message": "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:04:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user1", "message": "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:06:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user1", "message": "Échec de connexion", "connexion": ("192.168.1.15", "22")},
    {"horodatage": "2026-12-03T11:08:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user1", "message": "Échec de connexion", "connexion": ("192.168.1.15", "22")},

    # Cas 3 - RIEN : 5 échecs étalés sur 40 minutes depuis 192.168.1.20
    {"horodatage": "2026-12-03T12:00:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user2", "message": "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:10:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user2", "message": "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:20:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user2", "message": "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:30:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user2", "message": "Échec de connexion", "connexion": ("192.168.1.20", "22")},
    {"horodatage": "2026-12-03T12:40:00", "niveau": "WARNING", "source": "Security", "evenement": "4625", "utilisateur": "user2", "message": "Échec de connexion", "connexion": ("192.168.1.20", "22")},

    # Cas 4 - IGNORÉ : connexion réussie (4624), ne compte pas comme un échec
    {"horodatage": "2026-12-03T13:00:00", "niveau": "INFO", "source": "Security", "evenement": "4624", "utilisateur": "admin", "message": "Connexion réussie", "connexion": ("192.168.1.10", "22")},
]

    
liste_ip = ip_error(logs_tests)

for ip in liste_ip:
    print(f"Adresse IP trouvée : {ip}")
    

afficher_compteurs(compter_occurrences(logs_tests))

print("\nRésultats de la détection de force brute :")
afficher_resultats(detecter_force_brute(logs_tests))