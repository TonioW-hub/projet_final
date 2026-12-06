# projet_final

Projet final de Python (ING3 APP, ECE).

Le programme récupère les journaux d'événements du PC sur lequel il est lancé (Windows ou Linux), les convertit en fichiers .txt dans le dossier `data/` (un événement par ligne), puis les lit, les parse, les filtre et les normalise. Une analyse de sécurité (IP blacklistées, force brute, moteur de règles) est ensuite lancée sur les mêmes logs. Un jeu de données de test (`tests/logs_test.txt`) permet de lancer tout le pipeline sans récupérer les journaux du PC.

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

### Jeu de données de test (mode par défaut)

Pour lancer tout le pipeline (modules 1 à 4) sur le jeu de test fourni, sans menu ni droits administrateur, sur n'importe quel système :

```bash
python main.py
```

`tests/logs_test.txt` contient des erreurs avec IP, des tentatives de force brute (forte, faible et non suspecte), un payload JSON, des lignes brutes et vides, ainsi que des lignes invalides qui doivent être filtrées.

Un ou plusieurs autres fichiers au même format peuvent être donnés ; ils sont lus les uns après les autres avec `yield from` :

```bash
python main.py --test fichier1.txt fichier2.txt
```

### Journaux du PC

Sous Windows, depuis un terminal lancé en administrateur :

```bash
python main.py --pc
```

Sous Linux, avec `sudo` pour avoir accès à tous les journaux, en appelant directement le Python de l'environnement (un simple `sudo python` utiliserait le Python du système, qui n'a pas `evtx`, et le programme s'arrêterait dès l'import) :

```bash
sudo env/bin/python main.py --pc
```

En mode `--pc`, le programme récupère les journaux du PC dans `data/`, puis affiche un menu pour lire les fichiers ligne par ligne et choisir celui à traiter (`t`).

### Déroulement

Dans les deux modes, le programme :

1. lit les fichiers ligne par ligne (générateurs) et parse chaque ligne en dictionnaire (module 1) ;
2. filtre, normalise et route les logs avec `match-case` (module 2) ;
3. lance l'analyse de sécurité sur les logs valides : IP et ensembles, compteurs, force brute (module 3), puis moteur de règles (module 4) ;
4. écrit le rapport d'audit des variables dans `audit_report.txt`.

Les fichiers sont relus à chaque étape au lieu d'être gardés en mémoire.

`python main.py -h` affiche l'aide des options.

Pour tester un module seul, il faut le lancer depuis la racine du projet avec `-m` (les dossiers sont séparés par des points) :

```bash
python -m module_4.flexible_rule_engine
```

## Structure du dépôt

```
projet_final/
├── main.py                  # point d'entrée
├── donnees_test.py          # jeu de test Python (tests du module 4 seul)
├── requirements.txt
├── tests/
│   └── logs_test.txt        # jeu de données de test utilisé par main.py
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
