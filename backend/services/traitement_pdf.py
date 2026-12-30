import pymupdf


def extraire_texte_pdf(chemin_fichier):
    """
    Extrait le texte d'un document PDF.
    """
    texte = []

    with pymupdf.open(chemin_fichier) as document:
        for page in document:
            contenu = page.get_text()
            if contenu.strip():
                texte.append(contenu)

    resultat = "\n".join(texte).strip()

    if not resultat:
        raise ValueError("Aucun texte exploitable trouvé dans le PDF.")

    return resultat
