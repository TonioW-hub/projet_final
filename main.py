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