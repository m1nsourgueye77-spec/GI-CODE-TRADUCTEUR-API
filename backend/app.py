from flask import Flask, jsonify
from flask_cors import CORS

# Importation des routes
from backend.routes.fichiers import fichiers_bp
from backend.routes.traduction import traduction_bp

# Initialisation de Flask
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Autoriser la communication entre le frontend et l'API
CORS(app)

# Enregistrement du Blueprint des fichiers
app.register_blueprint(fichiers_bp)
app.register_blueprint(traduction_bp)

# Route d'accueil
@app.route("/", methods=["GET"])
def accueil():
    return jsonify({
        "application": "GI.CODE TRADUCTEUR API",
        "version": "1.0.0",
        "statut": "API opérationnelle",
        "message": "Bienvenue sur l'API de Gi.Code Formation."
    })


# Vérification de l'état du serveur
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "success",
        "message": "Le serveur Gi.Code fonctionne correctement."
    })


# Démarrage du serveur
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )