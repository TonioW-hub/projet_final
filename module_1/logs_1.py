def ligneByLigne(PATH):
    with open(PATH, "r", encoding="utf-8") as f:
        for ligne in f:
            yield ligne.rstrip("\n")
            
def multiLignes(PATH, n):
    with open(PATH, "r", encoding="utf-8", errors="replace") as f:
        for i, ligne in enumerate(f):
            if i >= n:
                break
            yield ligne.rstrip("\n")

def lire_plusieurs(chemins):
    for chemin in chemins:
        yield from ligneByLigne(chemin)

def multiFichiers(PATHS, n):
    for path in PATHS:
        yield from multiLignes(path, n)
        print(f"\n\n\n\n[!] Fin du fichier {path}.\n\n\n\n")
        
def choixFichier(txt_files):

    while True:
        choix = input(
            "Types de lecture :\n"
            "1. Lire un fichier ligne par ligne\n"
            "2. Lire plusieurs fichiers (n lignes)\n"
            "q pour quitter\n"
            "Votre choix : "
        )

        if choix == "q":
            return None

        if not choix.isdigit() or int(choix) not in [1, 2]:
            print("Choix invalide. Veuillez réessayer.")
            continue

        if int(choix) == 1:

            generateurs = [ligneByLigne(path) for path in txt_files]

            for i, path in enumerate(txt_files):
                print(f"Option {i}: {path}")

            while True:
                choix = input(
                    "Fichier à lire (0, 1, 2, ...) ou q pour quitter : "
                )

                if choix == "q":
                    break

                if not choix.isdigit() or int(choix) >= len(txt_files):
                    print("Choix invalide. Veuillez réessayer.")
                    continue

                choix = int(choix)

                while True:
                    try:
                        print(f"[{choix}] {next(generateurs[choix])}")
                    except StopIteration:
                        print(f"[!] Fin du fichier {choix}.")
                        break

                    suite = input(
                        "Entrée pour lire la ligne suivante, "
                        "t pour traiter ce fichier, q pour revenir : "
                    )

                    if suite == "t":
                        return txt_files[choix]

                    if suite == "q":
                        break

        elif int(choix) == 2:

            nbr_lignes = input("Nombre de lignes à lire : ")

            if not nbr_lignes.isdigit() or int(nbr_lignes) <= 0:
                print("Nombre de lignes invalide. Veuillez réessayer.")
                continue

            print(f"Lecture de {nbr_lignes} lignes pour chaque fichier.")

            for ligne in multiFichiers(txt_files, int(nbr_lignes)):
                print(f"[+] {ligne}")

