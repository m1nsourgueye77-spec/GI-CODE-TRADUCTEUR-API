from docx import Document


def extraire_texte_docx(chemin_fichier):
    """
    Extrait le texte d'un document Word DOCX.
    """
    document = Document(chemin_fichier)

    elements = []

    # Extraction des paragraphes
    for paragraphe in document.paragraphs:
        contenu = paragraphe.text.strip()
        if contenu:
            elements.append(contenu)

    # Extraction du contenu des tableaux
    for tableau in document.tables:
        for ligne in tableau.rows:
            cellules = [
                cellule.text.strip()
                for cellule in ligne.cells
                if cellule.text.strip()
            ]
            if cellules:
                elements.append(" | ".join(cellules))

    resultat = "\n".join(elements).strip()

    if not resultat:
        raise ValueError("Aucun texte exploitable trouvé dans le document Word.")

    return resultat
