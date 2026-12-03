def parsing_ligne(ligne):
    part=ligne.split(" | ")
    dictionnaire= {"horodatage" : part[0], "niveau" : part[1], "source" : part[2], "evenement" : part[3] , "utilisateur" : part[4] , "ip" : part[5], "port" : part[6], "message" : part[7]}
    for cle,valeur in dictionnaire.items() :
        dictionnaire[cle]=None if valeur == "-" else valeur
    dictionnaire["connexion"] = (dictionnaire.pop("ip"), dictionnaire.pop("port"))

    return dictionnaire


ligne = "2026-11-30T14:57:15Z | INFO | michkalaptop | sudo | - | - | - | michka : TTY=pts/0 ; USER=root"
print(parsing_ligne(ligne))
