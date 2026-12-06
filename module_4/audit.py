from datetime import datetime
from pathlib import Path
from collections import defaultdict
import types
from typing import Any

RAPPORT: Path = Path(__file__).resolve().parent.parent / "audit_report.txt"


def audit(variables, titre):
    groupes = defaultdict(list)
    for key, value in variables.items():
        if not key.startswith("__"):
            groupes[categorie(value)].append((key, value))
    try:
        with open(RAPPORT, "a", encoding="utf-8") as f:
            nb = sum(len(elements) for elements in groupes.values())
            f.write(f"\n----- {titre} ({nb} variables) -----\n")
            for cat, elements in groupes.items():
                f.write(f"\n--- {cat} ---\n")
                for key, value in elements:
                    f.write(f"{key:20} {type(value).__name__}\n")
    except Exception as e:
        print(f"[!] écriture du rapport d'audit : {e}")

def categorie(valeur):
    match valeur:
        case types.ModuleType():
            return "modules"
        case type():
            return "classes"
        case _ if callable(valeur):
            return "fonctions"
        case _:
            return "données"


def nouveau_rapport():
    try:
        with open(RAPPORT, "w", encoding="utf-8") as f:
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"========== RAPPORT D'AUDIT : {date} ==========\n")
    except Exception as e:
        print(f"[!] création du rapport d'audit : {e}")
