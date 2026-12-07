# projet_final

Projet final de Python (ING3 APP, ECE).

Le programme analyse des journaux d'événements. Il peut récupérer ceux du PC sur lequel il est lancé (Windows ou Linux) et les convertir en fichiers .txt dans le dossier `data/` (un événement par ligne), ou travailler sur le jeu de données de test fourni (`tests/logs_test.txt`). Les logs sont ensuite lus, parsés, filtrés, normalisés et classés, puis passent par une analyse de sécurité (IP en erreur et blacklistées, compteurs, force brute, moteur de règles) et un audit des variables en mémoire. Des graphiques et un rapport notebook illustrent les résultats.

## Avancement

| Module | Fichiers | Rôle | État |
|---|---|---|---|
| 1 | `recup_logs.py` | Récupération des journaux du PC en .txt | Fonctionnel |
| 1 | `logs_1.py` | Lecture ligne par ligne avec des générateurs (`yield`, `yield from`) et menu interactif | Fonctionnel |
| 1 | `parsing_modelisation.py` | Transformation de chaque ligne en dictionnaire (avec tuple `(ip, port, protocole)` et payload JSON), en tuple de connexion ou en chaîne brute | Fonctionnel |
| 2 | `filtrage.py`, `normalisation.py`, `analyse.py` | Filtrage (`filter` + `lambda`), normalisation (`map` + f-string), routage des trois formats (`match-case`) | Fonctionnel |
| 3 | `gestion_des_ensembles.py` | IP en erreur (`set`), blacklist (`frozenset`) et opérations `\|`, `&`, `-`, `^` | Fonctionnel |
| 3 | `accumulation_dynamique.py` | Compteurs par niveau, source et utilisateur (`defaultdict`) | Fonctionnel |
| 3 | `flux_et_boucles.py` | Détection de force brute (`while`, `for`, `break`, `continue`, `else`) | Fonctionnel |
| 4 | `flexible_rule_engine.py` | Moteur de règles `apply_security_rules(*args, **kwargs)`, une règle qui échoue n'arrête pas les autres | Fonctionnel |
| 4 | `audit.py` | Rapport des variables chargées (`globals()` / `locals()`), classées par catégorie, dans `audit_report.txt` | Fonctionnel |
| – | `graphiques.py`, `rapport_projet_python.ipynb` | Graphiques Matplotlib et rapport de synthèse | Fonctionnel |

## Fonctionnement du module 1

### Format des fichiers .txt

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

Le programme copie ensuite les fichiers texte classiques de `/var/log` qui existent sur la distribution (`auth.log` et `syslog` sur Debian/Ubuntu/Kali, `secure` et `messages` sur Fedora/RHEL, entre autres) sous le nom `data/<nom>.txt`. Ces fichiers sont copiés tels quels, ils gardent donc leur format d'origine et ne suivent pas le format décrit plus haut : leurs lignes sont traitées comme des chaînes brutes.

Sans `sudo`, `journalctl` ne montre que les journaux de l'utilisateur et la copie des fichiers de `/var/log` peut être refusée (le fichier concerné est alors ignoré avec un message `[!]`).

Les autres systèmes (macOS par exemple) ne sont pas pris en charge pour la récupération : le programme affiche un message et ne produit aucun fichier. Le jeu de test fonctionne partout.

### Parsing

`parsing_ligne()` transforme chaque ligne lue selon son nombre de champs :

| Ligne | Résultat |
|---|---|
| 8 champs (format ci-dessus) | Dictionnaire |
| 3 champs `ip \| port \| protocole` | Tuple de connexion, par exemple `('10.0.0.5', '22', 'SSH')` |
| Autre chose | Chaîne brute nettoyée (une ligne vide donne `""`, supprimée ensuite par `filter(None, ...)`) |

Dans le dictionnaire, les `-` deviennent `None`, l'IP et le port sont regroupés dans le tuple `connexion` avec le protocole déduit du port (22 SSH, 53 DNS, 80 HTTP, 443 HTTPS, 445 SMB, 3389 RDP, `None` sinon), et le champ `payload` contient le message décodé s'il s'agit d'un objet JSON, ou le texte brut sinon :

```python
{
    "horodatage": "2026-12-03T09:15:00Z",
    "niveau": "ERROR",
    "source": "Application",
    "evenement": "1001",
    "utilisateur": "bob",
    "message": '{"code": 500}',
    "connexion": ("172.16.0.8", "443", "HTTPS"),
    "payload": {"code": 500}
}
```

Le module 2 route ensuite ces trois formats avec `match-case` (erreur, avec ou sans code dans le payload, connexion, log structuré ou log brut). Seuls les dictionnaires valides passent à l'analyse de sécurité.

## Installation

Prérequis :

- Windows ou Linux pour récupérer les journaux du PC (le jeu de test fonctionne sur tous les systèmes)
- Python 3.10 minimum pour le code (`match`/`case`) ; les versions figées dans `requirements.txt` ont été testées avec Python 3.13 et 3.14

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

Puis installation des dépendances (`evtx` pour les journaux Windows, `matplotlib` pour les graphiques) :

```bash
pip install -r requirements.txt
```

## Utilisation

### Menu des modules

Une fois les fichiers choisis, le programme affiche un menu pour lancer le module de son choix :

```
1. Module 1 - Lecture et parsing
2. Module 2 - Filtrage, normalisation, routage
3. Module 3 - Ensembles, compteurs, force brute
4. Module 4 - Moteur de règles, audit
5. Tout lancer
q. Quitter
```

Avec l'option `--auto`, les quatre modules sont lancés à la suite, sans menu.

### Jeu de données de test (mode par défaut)

Pour travailler sur le jeu de test fourni, sans droits administrateur, sur n'importe quel système :

```bash
python main.py          # menu des modules
python main.py --auto   # tout le pipeline d'une seule commande
```

`tests/logs_test.txt` contient des erreurs avec IP, des tentatives de force brute (forte, faible et non suspecte), des payloads JSON, des tuples de connexion, des lignes brutes et vides, ainsi que des lignes invalides qui doivent être filtrées.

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

En mode `--pc`, le programme récupère les journaux du PC dans `data/`, puis affiche un menu pour lire les fichiers ligne par ligne et choisir celui à traiter (`t`). Le menu des modules s'affiche ensuite.

### Déroulement

Avec le choix « Tout lancer » ou l'option `--auto`, le programme :

1. lit les fichiers ligne par ligne (générateurs) et transforme chaque ligne en dictionnaire, tuple de connexion ou chaîne brute (module 1) ;
2. filtre, normalise et route les trois formats avec `match-case` (module 2) ;
3. lance l'analyse de sécurité sur les dictionnaires valides : IP et ensembles, compteurs, force brute (module 3), puis moteur de règles (module 4) ;
4. écrit le rapport d'audit des variables dans `audit_report.txt`, recréé à chaque lancement (module 4).

Les fichiers sont relus à chaque étape au lieu d'être gardés en mémoire.

`python main.py -h` affiche l'aide des options.

### Graphiques et rapport

```bash
python graphiques.py
```

Le script analyse le jeu de test et régénère trois graphiques à la racine du projet : la répartition des logs par niveau (`graphique_niveaux.png`), le niveau de risque de force brute par IP (`graphique_risque_ip.png`) et la chronologie des échecs de connexion (`graphique_chronologie.png`). Chaque graphique s'ouvre aussi dans une fenêtre, qu'il faut fermer pour passer au suivant. Les images sont enregistrées dans le dossier courant : il faut donc lancer le script depuis la racine du projet pour qu'elles remplacent celles du rapport.

Le rapport `rapport_projet_python.ipynb` présente le projet module par module et reprend ces graphiques. Il ne contient pas de code à exécuter : il s'ouvre directement dans VS Code, Jupyter ou sur GitHub.

## Structure du dépôt

```
projet_final/
├── main.py                       # point d'entrée (menu, options --test, --pc et --auto)
├── graphiques.py                 # génération des graphiques
├── rapport_projet_python.ipynb   # rapport de synthèse
├── graphique_niveaux.png         # graphiques générés par graphiques.py
├── graphique_risque_ip.png
├── graphique_chronologie.png
├── requirements.txt
├── enonce.docx                   # énoncé du projet
├── tests/
│   └── logs_test.txt             # jeu de données de test utilisé par main.py
├── module_1/                     # ingestion des journaux
│   ├── __init__.py
│   ├── recup_logs.py
│   ├── logs_1.py
│   └── parsing_modelisation.py
├── module_2/                     # pipeline fonctionnel
│   ├── __init__.py
│   ├── analyse.py
│   ├── filtrage.py
│   └── normalisation.py
├── module_3/                     # agrégation et analyse de sécurité
│   ├── __init__.py
│   ├── accumulation_dynamique.py
│   ├── flux_et_boucles.py
│   └── gestion_des_ensembles.py
├── module_4/                     # moteur de règles et audit
│   ├── __init__.py
│   ├── audit.py
│   └── flexible_rule_engine.py
├── data/                         # créé en mode --pc, journaux en .txt (ignoré par Git)
└── audit_report.txt              # créé au lancement (ignoré par Git)
```

## Équipe

Antoine WEISS, Michaël ROMARY et Eloi OZANNE
