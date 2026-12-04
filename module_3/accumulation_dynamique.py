from collections import defaultdict

from module_2.filtrage import filtrer_logs
from module_2.normalisation import normalisation_logs


def compter_occurrences(logs):
    """Compte en un seul passage les logs par niveau, source, utilisateur et événement.
    
    On utilise des defaultdict pour éviter les KeyError et simplifier le code."""
    par_niveau: defaultdict[str, int] = defaultdict(int)
    par_source: defaultdict[str, int] = defaultdict(int)
    par_utilisateur: defaultdict[str, int] = defaultdict(int)
    nv_utilisateur: defaultdict[str, defaultdict[str, int]] = defaultdict(lambda: defaultdict(int))


    # On parcourt les logs filtrés et normalisés pour compter les occurrences
    for log in normalisation_logs(filtrer_logs(logs)):
        niveau = log.get("niveau") or "inconnu"
        utilisateur = log.get("utilisateur") or "anonyme"

        par_niveau[niveau] += 1                      # pas de KeyError : la clé est créée à 0
        par_source[log.get("source") or "inconnue"] += 1
        par_utilisateur[utilisateur] += 1
        nv_utilisateur[utilisateur][niveau] += 1

    # On retourne un dictionnaire contenant les compteurs
    return {
        "niveau": par_niveau,
        "source": par_source,
        "utilisateur": par_utilisateur,
        "nv_utilisateur": nv_utilisateur,
    }

#compter_occurrences(logs) renvoie un dictionnaire de compteurs, où chaque compteur est un defaultdict.
def afficher_compteurs(compteurs: dict[str, defaultdict]):
    for categorie, compteur in compteurs.items():
        print(f"\nCatégorie : {categorie}")
        for cle, valeur in sorted(compteur.items()):
            if isinstance(valeur, dict):
                valeur = dict(valeur)
            print(f"  {cle:15} {valeur}")