# projet_final

Projet final de Python (ING3 APP, ECE) [à compléter : consigne du projet et objectif global de l'outil].

Pour l'instant le programme récupère les journaux d'événements du PC sur lequel il est lancé (Windows ou Linux) et les convertit en fichiers .txt dans le dossier `data/`, avec un événement par ligne, pour pouvoir ensuite les traiter avec les modules suivants.

## Avancement

Le projet est découpé en 4 modules et seul le module 1 contient du code pour le moment :

| Module | Fichiers | Rôle | État |
|---|---|---|---|
| 1 | `recup_logs.py` | Récupération des journaux du PC en .txt | Fonctionnel |
| 1 | `logs_1.py` | Lecture des .txt ligne par ligne avec des générateurs | Écrit, pas encore appelé depuis `main.py` |
| 1 | `logs_2.py`, `parsing_modelisation.py` | [à compléter] | Fichiers vides |
| 2 | `analyse.py`, `filtrage.py`, `normalisation.py` | [à compléter] | Fichiers vides |
| 3 | `accumulation_dynamique.py`, `flux_et_boucles.py`, `gestion_des_ensembles.py` | [à compléter] | Fichiers vides |
| 4 | `flexible_rule_engine.py` | [à compléter] | Fichier vide |

## Fonctionnement du module 1

### Format de sortie

Chaque événement est écrit sur une ligne, avec des champs séparés par ` | ` :

```
horodatage | niveau | source | événement | utilisateur | ip | port | message
```

- Horodatage en UTC, à la seconde près
- Niveau ramené à `CRITICAL`, `ERROR`, `WARNING` ou `INFO`
- Champ vide remplacé par `-`
- Caractère `|` remplacé par `/` dans les valeurs (pour ne pas casser le découpage)
- Message limité à 300 caractères

Les lignes sont écrites une par une au fil de la lecture, rien n'est donc gardé en mémoire même sur un gros journal.

### Windows

Sous Windows le programme exporte trois journaux avec `wevtutil` dans un dossier temporaire puis les convertit en .txt avec la bibliothèque `evtx` (le fichier .evtx brut est donc supprimé dès la fin de la conversion et seul le .txt reste) :

| Journal | Événements récupérés | Fichier produit |
|---|---|---|
| Security | Connexions réussies (4624) et échouées (4625) | `data/Security.txt` |
| System | 7 derniers jours | `data/System.txt` |
| Application | 7 derniers jours | `data/Application.txt` |

Windows classe les échecs de connexion comme de simples informations (ce qui se discute), les événements 4625, 4771 et 4776 du fournisseur `Microsoft-Windows-Security-Auditing` sont donc remontés en `WARNING`.

Le journal Security demande un terminal lancé en administrateur. Sans ça il est ignoré avec un message `[!]` et les deux autres journaux sont quand même récupérés.

### Linux

Sous Linux la sortie de `journalctl` (7 derniers jours, au format JSON) est convertie directement en `data/journal.txt` sans passer par un fichier brut. L'utilisateur, l'IP et le port restent vides pour l'instant parce qu'ils se trouvent dans le message et seront extraits au parsing.

Le programme copie ensuite les fichiers texte classiques de `/var/log` qui existent sur la distribution (`auth.log` et `syslog` sur Debian/Ubuntu/Kali, `secure` et `messages` sur Fedora/RHEL, entre autres) sous le nom `data/<nom>.txt`. Ces fichiers sont copiés tels quels, ils gardent donc leur format d'origine et ne suivent pas le format décrit plus haut.

Sans `sudo`, `journalctl` ne montre que les journaux de l'utilisateur et la copie des fichiers de `/var/log` peut être refusée (le fichier concerné est alors ignoré avec un message `[!]`).

Les autres systèmes (macOS par exemple) ne sont pas pris en charge : le programme affiche un message et ne produit aucun fichier.

## Installation

Prérequis :

- Windows ou Linux
- Python 3.10 minimum (le code utilise `match`/`case`), l'environnement du projet a été créé en 3.11

```bash
git clone https://github.com/TonioW-hub/projet_final.git
cd projet_final
python -m venv env
```

Activation de l'environnement :

```bash
# Windows (PowerShell)
env\Scripts\activate
# Linux
source env/bin/activate
```

Puis installation de la seule dépendance (`evtx`) :

```bash
pip install -r requirements.txt
```

## Utilisation

Sous Windows, depuis un terminal lancé en administrateur :

```bash
python main.py
```

Sous Linux, avec `sudo` pour avoir accès à tous les journaux, en appelant directement le Python de l'environnement (un simple `sudo python` utiliserait le Python du système, qui n'a pas `evtx`, et le programme s'arrêterait dès l'import) :

```bash
sudo env/bin/python main.py
```

Les fichiers produits se trouvent ensuite dans le dossier `data/` à la racine du projet.

## Structure du dépôt

```
projet_final/
├── main.py              # point d'entrée
├── requirements.txt
├── module_1/            # ingestion des journaux
│   ├── recup_logs.py
│   ├── logs_1.py
│   ├── logs_2.py
│   └── parsing_modelisation.py
├── module_2/
│   ├── analyse.py
│   ├── filtrage.py
│   └── normalisation.py
├── module_3/
│   ├── accumulation_dynamique.py
│   ├── flux_et_boucles.py
│   └── gestion_des_ensembles.py
├── module_4/
│   └── flexible_rule_engine.py
└── data/                # créé au lancement, journaux en .txt
```

## Équipe

[à compléter : membres de l'équipe et répartition du travail]
