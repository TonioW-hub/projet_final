import sys
from donnees_test import logs_tests

# ==========================
# IMPORTS MODULE 1
# ==========================

from module_1.recup_logs import export_pc_logs
from module_1.logs_1 import ligne_par_ligne, choix_fichier
from module_1.parsing_modelisation import parsing_ligne

# ==========================
# IMPORTS MODULE 2
# ==========================

from module_2.filtrage import filtrer_logs
from module_2.normalisation import normalisation_logs
from module_2.analyse import analyser_structure

# ==========================
# IMPORTS MODULE 3
# ==========================

from module_3.gestion_des_ensembles import ip_error, operations_ensembles
from module_3.accumulation_dynamique import compter_occurrences
from module_3.accumulation_dynamique import afficher_compteurs
from module_3.flux_et_boucles import detecter_force_brute, afficher_resultats

# ==========================
# IMPORTS MODULE 4
# ==========================

from module_4.flexible_rule_engine import (
    apply_security_rules,
    detecter_erreurs,
    detecter_blacklists,
)

from module_4.audit import audit


# ##########################################################
# PARTIE 1 : TRAITEMENT DES VRAIS LOGS DU PC (modules 1 et 2)
# ##########################################################

# ==========================
# MODULE 1 : RÉCUPÉRATION
# ==========================

print("\n========== RÉCUPÉRATION DES LOGS ==========")

txt_files = list(export_pc_logs())

if not txt_files:
    print("Aucun fichier disponible.")
    sys.exit()

chemin = choix_fichier(txt_files)

if chemin is None:
    print("Arrêt du programme.")
    sys.exit()

# ==========================
# MODULE 1 : LECTURE ET PARSING
# ==========================

print("\n========== LECTURE ET PARSING ==========")

# Lecture des lignes du fichier (générateur : une ligne à la fois)
lignes = ligne_par_ligne(chemin)

# Transformation des lignes brutes en dictionnaires
logs = map(parsing_ligne, lignes)

# ==========================
# MODULE 2 : FILTRAGE
# ==========================

print("\n========== FILTRAGE ==========")

logs_filtres = filtrer_logs(logs)

# ==========================
# MODULE 2 : NORMALISATION
# ==========================

print("\n========== NORMALISATION ==========")

logs_normalises = normalisation_logs(logs_filtres)

# ==========================
# MODULE 2 : ANALYSE DES STRUCTURES
# ==========================

print("\n========== ANALYSE DES STRUCTURES ==========")

resultats = map(analyser_structure, logs_normalises)

for resultat in resultats:
    if resultat is not None:
        print(resultat)


# ##########################################################
# PARTIE 2 : ANALYSE DE SÉCURITÉ SUR LE JEU DE TEST (modules 3 et 4)
# ##########################################################

print("\n\n========== ANALYSE DE SÉCURITÉ (jeu de données de test) ==========")

# ==========================
# MODULE 3 : ENSEMBLES ET IP
# ==========================

print("\n========== MODULE 3 : IP ET ENSEMBLES ==========")

liste_ip = ip_error(logs_tests)

if liste_ip:
    for ip in sorted(liste_ip):
        print(f"Adresse IP ayant généré une erreur : {ip}")
else:
    print("Aucune IP n'a généré d'erreur.")

# Opérations d'ensembles entre les IP en erreur et la blacklist (frozenset)
libelles = {
    "intersection": "IP en erreur ET blacklistées (&)",
    "difference": "IP en erreur NON blacklistées (-)",
    "union": "Toutes les IP à surveiller (|)",
    "difference_symetrique": "IP dans un seul des deux ensembles (^)",
}

print()
for operation, ips in operations_ensembles(liste_ip).items():
    print(f"{libelles[operation]} : {sorted(ips) if ips else 'aucune'}")

# ==========================
# MODULE 3 : COMPTEURS (defaultdict)
# ==========================

print("\n========== MODULE 3 : COMPTEURS ==========")

afficher_compteurs(compter_occurrences(logs_tests))

# ==========================
# MODULE 3 : FORCE BRUTE
# ==========================

print("\n========== MODULE 3 : DÉTECTION DE FORCE BRUTE ==========")

afficher_resultats(detecter_force_brute(logs_tests))

# ==========================
# MODULE 4 : MOTEUR DE RÈGLES
# ==========================

print("\n========== MODULE 4 : MOTEUR DE RÈGLES ==========")

# Les règles sont passées comme des fonctions (*args),
# les logs et les réglages comme des arguments nommés (**kwargs)
resultats_regles = apply_security_rules(
    detecter_erreurs,
    detecter_blacklists,
    detecter_force_brute,
    logs=logs_tests,
    niveaux=["ERROR", "CRITICAL"],
    seuil=5,
)

# Affichage adapté au type de résultat de chaque règle
for nom_regle, resultat in resultats_regles.items():
    print(f"\n[Règle : {nom_regle}]")
    match resultat:
        case list():
            print(f"  {len(resultat)} log(s) trouvé(s)")
            for log in resultat:
                print(f"  - {log.get('horodatage')} | {log.get('niveau')}"
                      f" | {log.get('message')}")
        case set() | frozenset():
            print(f"  {sorted(resultat) if resultat else 'aucune IP'}")
        case dict():
            afficher_resultats(resultat)
        case _:
            print(f"  {resultat}")

# audit des variables globales de main.py
audit(globals(), "variables globales de main.py")

print("\n========== FIN DU TRAITEMENT ==========")
