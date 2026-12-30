from flask import Blueprint, request, jsonify

from backend.services.moteur_traduction import traduire, ErreurTraduction



traduction_bp = Blueprint("traduction", __name__)


@traduction_bp.route("/api/traduire", methods=["POST"])
def traduire_texte():

    donnees = request.get_json(silent=True)

    if not donnees:
        return jsonify({
            "status": "error",
            "message": "Veuillez envoyer des données JSON."
        }), 400

    texte = donnees.get("texte", "")
    langue_source = donnees.get("langue_source", "")
    langue_cible = donnees.get("langue_cible", "")

    try:
        resultat = traduire(
            texte,
            langue_source,
            langue_cible
        )

        return jsonify({
            "status": "success",
            "message": "Traduction effectuée avec succès.",
            "resultat": resultat
        }), 200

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