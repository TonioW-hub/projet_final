from collections import Counter
import matplotlib.pyplot as plt

from main import SourceLogs, FICHIER_TEST
from module_3.accumulation_dynamique import compter_occurrences
from module_3.flux_et_boucles import detecter_force_brute

# Chargement des logs
logs = SourceLogs([FICHIER_TEST], filtrer=True)
logs_liste = list(logs)

# 1. Logs par niveau
compteurs = compter_occurrences(logs_liste)
niveaux = dict(compteurs["niveau"])

plt.figure(figsize=(8, 5))
plt.bar(niveaux.keys(), niveaux.values())
plt.title("Nombre de logs par niveau")
plt.xlabel("Niveau")
plt.ylabel("Nombre de logs")
plt.tight_layout()
plt.savefig("graphique_niveaux.png")
plt.show()

# Détection de force brute
resultats = detecter_force_brute(logs_liste)
print("Résultats de détection :", resultats)


# 2. Niveau de risque par adresse IP

couleurs = {
    "forte": "red",
    "faible": "orange",
    "aucune": "green"
}

ips = list(resultats.keys())
niveaux_risque = list(resultats.values())

couleurs_barres = [
    couleurs.get(niveau, "gray")
    for niveau in niveaux_risque
]

plt.figure(figsize=(9, 5))

plt.bar(
    ips,
    [3 if niveau == "forte" else 2 if niveau == "faible" else 1
     for niveau in niveaux_risque],
    color=couleurs_barres
)

plt.title("Niveau de risque par adresse IP")
plt.xlabel("Adresse IP")
plt.ylabel("Niveau de risque")
plt.yticks([1, 2, 3], ["Aucune", "Faible", "Forte"])
plt.tight_layout()
plt.savefig("graphique_risque_ip.png")
plt.show()

from datetime import datetime

# 3. Chronologie des échecs de connexion (événement 4625)

echecs = [
    log for log in logs_liste
    if log.get("evenement") == "4625"
    and log.get("connexion")
    and log["connexion"][0] is not None
]

plt.figure(figsize=(11, 6))

for ip in sorted(set(log["connexion"][0] for log in echecs)):
    logs_ip = [
        log for log in echecs
        if log["connexion"][0] == ip
    ]

    heures = [
        datetime.fromisoformat(log["horodatage"].replace("Z", "+00:00"))
        for log in logs_ip
    ]

    plt.scatter(
        heures,
        [ip] * len(heures),
        label=ip
    )

plt.title("Chronologie des échecs de connexion (4625)")
plt.xlabel("Heure")
plt.ylabel("Adresse IP")
plt.xticks(rotation=30)
plt.legend(title="Adresses IP")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("graphique_chronologie.png")
plt.show()