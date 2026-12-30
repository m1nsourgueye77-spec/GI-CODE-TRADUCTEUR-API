from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
import tempfile
import os

from backend.services.traitement_pdf import extraire_texte_pdf
from backend.services.traitement_docx import extraire_texte_docx
from backend.services.moteur_traduction import traduire, ErreurTraduction



fichiers_bp = Blueprint("fichiers", __name__)

FORMATS_AUTORISES = {".pdf", ".docx"}
TAILLE_MAX_FICHIER = 10 * 1024 * 1024  # 10 Mo


@fichiers_bp.route("/api/traduire-fichier", methods=["POST"])
def traduire_fichier():
    fichier = request.files.get("fichier")
    langue_source = request.form.get("langue_source", "")
    langue_cible = request.form.get("langue_cible", "")

    if not fichier or not fichier.filename:
        return jsonify({
            "status": "error",
            "message": "Veuillez sélectionner un fichier."
        }), 400

    nom_fichier = secure_filename(fichier.filename)
    extension = Path(nom_fichier).suffix.lower()

    if extension not in FORMATS_AUTORISES:
        return jsonify({
            "status": "error",
            "message": "Formats acceptés : PDF et DOCX."
        }), 400

    if not langue_source or not langue_cible:
        return jsonify({
            "status": "error",
            "message": "Veuillez préciser les langues source et cible."
        }), 400

    try:
        with tempfile.TemporaryDirectory() as dossier_temp:
            chemin = os.path.join(dossier_temp, nom_fichier)
            fichier.save(chemin)

            if os.path.getsize(chemin) > TAILLE_MAX_FICHIER:
                return jsonify({
                    "status": "error",
                    "message": "Le fichier dépasse la limite de 10 Mo."
                }), 413

            if extension == ".pdf":
                texte = extraire_texte_pdf(chemin)
            else:
                texte = extraire_texte_docx(chemin)

            resultat = traduire(
                texte,
                langue_source,
                langue_cible
            )

        return jsonify({
            "status": "success",
            "nom_fichier": nom_fichier,
            "texte_extrait": texte,
            "resultat": resultat
        }), 200

    except ValueError as erreur:
        return jsonify({
            "status": "error",
            "message": str(erreur)
        }), 400

    except ErreurTraduction as erreur:
        return jsonify({
            "status": "error",
            "message": str(erreur)
        }), 422

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Une erreur interne est survenue."
        }), 500
