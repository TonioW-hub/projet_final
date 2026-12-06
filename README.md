# projet_final

Projet final de Python (ING3 APP, ECE).

Le programme récupère les journaux d'événements du PC sur lequel il est lancé (Windows ou Linux), les convertit en fichiers .txt dans le dossier `data/` (un événement par ligne), puis les lit, les parse, les filtre et les normalise. Une analyse de sécurité (IP blacklistées, force brute, moteur de règles) est ensuite lancée sur un jeu de données de test (`donnees_test.py`).

## Avancement

| Module | Fichiers | Rôle | État |
|---|---|---|---|
| 1 | `recup_logs.py` | Récupération des journaux du PC en .txt | Fonctionnel |
| 1 | `logs_1.py` | Lecture ligne par ligne avec des générateurs (`yield`, `yield from`) et menu interactif | Fonctionnel |
| 1 | `parsing_modelisation.py` | Transformation de chaque ligne en dictionnaire, IP et port dans un tuple | Fonctionnel |
| 2 | `filtrage.py`, `normalisation.py`, `analyse.py` | Filtrage (`filter` + `lambda`), normalisation (`map` + f-string), routage (`match-case`) | Fonctionnel |
| 3 | `gestion_des_ensembles.py` | IP en erreur (`set`), blacklist (`frozenset`) et opérations `\|`, `&`, `-`, `^` | Fonctionnel |
| 3 | `accumulation_dynamique.py` | Compteurs par niveau, source et utilisateur (`defaultdict`) | Fonctionnel |
| 3 | `flux_et_boucles.py` | Détection de force brute (`while`, `for`, `break`, `continue`, `else`) | Fonctionnel |
| 4 | `flexible_rule_engine.py` | Moteur de règles `apply_security_rules(*args, **kwargs)` | Fonctionnel |
| 4 | `audit.py` | Rapport des variables chargées (`globals()` / `locals()`) dans `audit_report.txt` | Fonctionnel |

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

Sous Linux la sortie de `journalctl` (7 derniers jours, au format JSON) est convertie directement en `data/journal.txt` sans passer par un fichier brut. L'utilisateur, l'IP et le port restent vides : sous Linux, ils se trouvent dans le message.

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

Le programme :

1. récupère les journaux du PC dans `data/` ;
2. affiche un menu pour lire les fichiers ligne par ligne, puis choisir celui à traiter (`t`) ;
3. lit, parse, filtre, normalise et analyse ce fichier (modules 1 et 2) ;
4. lance l'analyse de sécurité sur le jeu de test `donnees_test.py` (modules 3 et 4) ;
5. écrit le rapport d'audit des variables dans `audit_report.txt`.

Pour tester un module seul, il faut le lancer depuis la racine du projet avec `-m` (les dossiers sont séparés par des points) :

```bash
python -m module_4.flexible_rule_engine
```

## Structure du dépôt

```
projet_final/
├── main.py                  # point d'entrée
├── donnees_test.py          # jeu de données de test (modules 3 et 4)
├── requirements.txt
├── module_1/                # ingestion des journaux
│   ├── __init__.py
│   ├── recup_logs.py
│   ├── logs_1.py
│   └── parsing_modelisation.py
├── module_2/                # pipeline fonctionnel
│   ├── __init__.py
│   ├── analyse.py
│   ├── filtrage.py
│   └── normalisation.py
├── module_3/                # agrégation et analyse de sécurité
│   ├── __init__.py
│   ├── accumulation_dynamique.py
│   ├── flux_et_boucles.py
│   └── gestion_des_ensembles.py
├── module_4/                # moteur de règles et audit
│   ├── __init__.py
│   ├── audit.py
│   └── flexible_rule_engine.py
├── data/                    # créé au lancement, journaux en .txt (ignoré par Git)
└── audit_report.txt         # créé au lancement (ignoré par Git)
```

## Équipe

Antoine WEISS, Michaël ROMARY et Eloi OZANNE
