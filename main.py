""""
import sys
sys.dont_write_bytecode = True

from module_1.recup_logs import export_pc_logs
from module_1.logs_1 import ligneByLigne

txt_files = list(export_pc_logs())
generateurs = [ligneByLigne(path) for path in txt_files]

for i, path in enumerate(txt_files):
    print(f"Option {i}: {path}")

while True:
    choix = input("Fichier à lire (0, 1, 2, ...) ou q pour quitter : ")

    if choix == "q":
        break

    if not choix.isdigit() or int(choix) >= len(txt_files):
        print("Choix invalide. Veuillez réessayer.")
        continue

    choix = int(choix)
    try:
        print(f"[{choix}] {next(generateurs[choix])}")
    except StopIteration:
        print(f"[!] Fin du fichier {choix}.")

"""""


# Importation des fonctions du module 2
from module_2.filtrage import filtrer_logs
from module_2.normalisation import normalisation_logs
from module_2.analyse import analyser_structure



# Données de test
logs_tests = [
    {
        "horodatage": "2026-12-03T08:15:00",
        "niveau": "INFO",
        "source": "System",
        "evenement": "6005",
        "utilisateur": "admin",
        "message": "Démarrage du système",
        "connexion": ("192.168.1.10", "443")
    },
    {
        "horodatage": "2026-12-03T08:20:00",
        "niveau": "ERROR",
        "source": "Security",
        "evenement": "4625",
        "utilisateur": "user1",
        "message": "Échec de connexion",
        "connexion": ("192.168.1.15", "22")
    },
    {
        "horodatage": "2026-12-03T08:25:00",
        "niveau": "WARNING",
        "source": "Application",
        "evenement": "1001",
        "utilisateur": "user2",
        "message": "Application ayant rencontré un problème",
        "connexion": ("192.168.1.20", None)
    },
    {
        "horodatage": "2026-12-03T08:30:00",
        "niveau": "CRITICAL",
        "source": "Security",
        "evenement": "4625",
        "utilisateur": "admin",
        "message": "Multiples tentatives de connexion échouées",
        "connexion": ("10.0.0.5", "3389")
    },
    {
        "horodatage": "2026-12-03T08:35:00",
        "niveau": "INFO",
        "source": "System",
        "evenement": "6006",
        "utilisateur": None,
        "message": "Arrêt du système",
        "connexion": (None, None)
    },
    {
        "horodatage": "2026-12-03T08:40:00",
        "niveau": "ERROR",
        "source": "Application",
        "evenement": "1002",
        "utilisateur": "user3",
        "message": "Erreur applicative",
        "connexion": (None, None)
    },
    {
        "horodatage": "2026-12-03T08:45:00",
        "niveau": "INFO",
        "source": "System",
        "message": "Événement système simplifié"
    },
    {
        "horodatage": "2026-12-03T08:50:00",
        "niveau": "UNKNOWN",
        "source": "System",
        "evenement": "9999",
        "utilisateur": "user4",
        "message": "Événement inconnu",
        "connexion": ("192.168.1.40", "443")
    }
]



# TEST 1 : FILTRAGE
print("\n========== FILTRAGE ==========")

logs_filtres = filtrer_logs(iter(logs_tests))

for log in logs_filtres:
    print(log)


# TEST 2 : NORMALISATION
print("\n========== NORMALISATION ==========")

# On recrée l'itérateur car celui du filtrage a été consommé
logs_filtres = filtrer_logs(iter(logs_tests))

logs_normalises = list(normalisation_logs(logs_filtres))

for log in logs_normalises:
    print(log)


# TEST 3 : ANALYSE DES STRUCTURES
print("\n========== ANALYSE DES STRUCTURES ==========")

resultats = list(map(analyser_structure, logs_normalises))

for resultat in resultats:
    print(resultat)