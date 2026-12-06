from module_1.logs_1 import lire_plusieurs
import json

PROTOCOLES = {"22": "SSH", "53": "DNS", "80": "HTTP", "443": "HTTPS",
              "445": "SMB", "3389": "RDP"}


def parsing_ligne(ligne):
    part = ligne.split(" | ")
    if (len(part) == 3):
        return tuple(part)
    if (len(part) != 8):
        return ligne.strip()
    dictionnaire = {"horodatage": part[0], "niveau": part[1],
                    "source": part[2], "evenement": part[3],
                    "utilisateur": part[4], "ip": part[5], "port": part[6],
                    "message": part[7]}
    for cle, valeur in dictionnaire.items():
        dictionnaire[cle] = None if valeur == "-" else valeur
    port = dictionnaire.pop("port")
    dictionnaire["connexion"] = (dictionnaire.pop("ip"), port,
                                 PROTOCOLES.get(port))
    message = dictionnaire.get("message")
    try:
        donnes = json.loads(message)
    except (json.JSONDecodeError, TypeError):
        dictionnaire["payload"] = message
    else:
        dictionnaire["payload"] = donnes if isinstance(donnes, dict) \
            else message
    return dictionnaire


def parsing_fichiers(chemin):
    for ligne in lire_plusieurs(chemin):
        yield parsing_ligne(ligne)
