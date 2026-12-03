def ligneByLigne(PATH):
    with open(PATH, "r") as f:
        for ligne in f:
            yield ligne.rstrip("\n")