import sys
sys.dont_write_bytecode = True

# ==========================
# IMPORTS MODULE 1
# ==========================

from module_1.recup_logs import export_pc_logs
from module_1.logs_1 import ligneByLigne, choixFichier
from module_1.parsing_modelisation import parsing_ligne


# ==========================
# IMPORTS MODULE 2
# ==========================

from module_2.filtrage import filtrer_logs
from module_2.normalisation import normalisation_logs
from module_2.analyse import analyser_structure


# ==========================
# MODULE 1 : RÉCUPÉRATION
# ==========================

print("\n========== RÉCUPÉRATION DES LOGS ==========")

txt_files = list(export_pc_logs())

if not txt_files:
    print("Aucun fichier disponible.")
    sys.exit()

chemin = choixFichier(txt_files)

if chemin is None:
    print("Arrêt du programme.")
    sys.exit()


# ==========================
# MODULE 1 : LECTURE ET PARSING
# ==========================

print("\n========== LECTURE ET PARSING ==========")

# Lecture des lignes du fichier
lignes = ligneByLigne(chemin)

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

print("\n========== FIN DU TRAITEMENT ==========")