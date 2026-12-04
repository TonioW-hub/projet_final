from module_1.logs_1 import lire_plusieurs

def parsing_ligne(ligne):
    part=ligne.split(" | ")
    if (len(part) != 8):
        return
    dictionnaire= {"horodatage" : part[0], "niveau" : part[1], "source" : part[2], "evenement" : part[3] , "utilisateur" : part[4] , "ip" : part[5], "port" : part[6], "message" : part[7]}
    for cle,valeur in dictionnaire.items() :
        dictionnaire[cle]=None if valeur == "-" else valeur
    dictionnaire["connexion"] = (dictionnaire.pop("ip"), dictionnaire.pop("port"))
    return dictionnaire

def parsing_fichiers(chemin):
    for ligne in lire_plusieurs(chemin):
        yield parsing_ligne(ligne)


if __name__ == "__main__":
    for i, log in enumerate(parsing_fichiers(["data/journal.txt"])):
        print(log)
        if i == 9:
            break
