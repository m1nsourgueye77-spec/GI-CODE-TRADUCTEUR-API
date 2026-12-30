import requests
from html import unescape
import re


API_URL = "https://api.mymemory.translated.net/get"

LANGUES_AUTORISEES = ("fr", "en")

LONGUEUR_MAX = 5000
LONGUEUR_MAX_REQUETE = 450
TIMEOUT = 15


class ErreurTraduction(Exception):
    """Erreur liée au processus de traduction."""
    pass


def decouper_texte(texte, taille_max=LONGUEUR_MAX_REQUETE):
    """
    Découpe un texte en segments sans perdre les espaces
    ni les retours à la ligne.

    Chaque segment respecte la taille maximale autorisée.
    """

    segments = []

    while texte:
        if len(texte) <= taille_max:
            segments.append(texte)
            break

        portion = texte[:taille_max]

        coupures = list(re.finditer(r"\s", portion))

        if coupures:
            position = coupures[-1].end()
        else:
            position = taille_max

        segment = texte[:position]

        segments.append(segment)
        texte = texte[position:]

    return segments


def traduire_segment(texte, langue_source, langue_cible):
    """
    Traduit un seul segment avec MyMemory.
    """

    parametres = {
        "q": texte,
        "langpair": f"{langue_source}|{langue_cible}"
    }

    try:
        reponse = requests.get(
            API_URL,
            params=parametres,
            timeout=TIMEOUT
        )

        reponse.raise_for_status()

    except requests.exceptions.Timeout:
        raise ErreurTraduction(
            "Le service de traduction met trop de temps à répondre."
        ) from None

    except requests.exceptions.ConnectionError:
        raise ErreurTraduction(
            "Impossible de contacter le service de traduction."
        ) from None

    except requests.exceptions.RequestException:
        raise ErreurTraduction(
            "Une erreur réseau est survenue."
        ) from None

    try:
        donnees = reponse.json()

    except ValueError:
        raise ErreurTraduction(
            "Le service a renvoyé une réponse invalide."
        ) from None

    if donnees.get("responseStatus") != 200:
        raise ErreurTraduction(
            donnees.get("responseDetails", "Échec de la traduction.")
        )

    traduction = donnees.get("responseData", {}).get(
        "translatedText"
    )

    if not traduction:
        raise ErreurTraduction(
            "Aucune traduction n'a été retournée."
        )

    return unescape(traduction)


def traduire(texte, langue_source, langue_cible):
    """
    Traduit un texte du français vers l'anglais
    ou de l'anglais vers le français.

    Les textes longs sont automatiquement découpés
    en segments de 450 caractères maximum.
    """

    if not isinstance(texte, str) or not texte.strip():
        raise ErreurTraduction(
            "Le texte à traduire est vide."
        )

    texte = texte.strip()

    if len(texte) > LONGUEUR_MAX:
        raise ErreurTraduction(
            f"Le texte dépasse la limite de {LONGUEUR_MAX} caractères."
        )

    if not isinstance(langue_source, str) or not isinstance(langue_cible, str):
        raise ErreurTraduction(
            "Les codes de langue doivent être des chaînes de caractères."
        )

    langue_source = langue_source.lower().strip()
    langue_cible = langue_cible.lower().strip()

    if langue_source not in LANGUES_AUTORISEES:
        raise ErreurTraduction(
            "Langue source non prise en charge."
        )

    if langue_cible not in LANGUES_AUTORISEES:
        raise ErreurTraduction(
            "Langue cible non prise en charge."
        )

    if langue_source == langue_cible:
        raise ErreurTraduction(
            "Les langues source et cible doivent être différentes."
        )

    segments = decouper_texte(texte)

    traductions = []

    for segment in segments:
        traduction = traduire_segment(
            segment,
            langue_source,
            langue_cible
        )

        traductions.append(traduction)

    return {
        "texte_original": texte,
        "traduction": "".join(traductions),
        "langue_source": langue_source,
        "langue_cible": langue_cible,
        "fournisseur": "MyMemory"
    }
