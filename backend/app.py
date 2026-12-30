"""Start the API with:  python app.py"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from werkzeug.exceptions import HTTPException

import config
from auth import auth_bp
from packages import packages_bp


def connect():
    client = MongoClient(config.MONGO_URI, serverSelectionTimeoutMS=5000)
    return client[config.MONGO_DB]


def create_app(db=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_IMAGE_BYTES
    app.db = connect() if db is None else db
    app.db.users.create_index("email", unique=True)
    app.db.packages.create_index("city_name")

    if config.CORS_ORIGINS:
        CORS(app, origins=config.CORS_ORIGINS)

    app.register_blueprint(auth_bp)
    app.register_blueprint(packages_bp)

    @app.get("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(config.UPLOAD_DIR, filename)

    @app.errorhandler(413)
    def too_large(_error):
        message = "The image must be smaller than 5 MB."
        return jsonify(message=message, errors={"package_image": message}), 413

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(message=error.description), error.code

    @app.errorhandler(PyMongoError)
    def database_error(error):
        app.logger.error("Database error: %s", error)
        return jsonify(message="The database is not reachable right now."), 503

    return app


if __name__ == "__main__":
    try:
        application = create_app()
    except ServerSelectionTimeoutError:
        raise SystemExit(
            "Could not connect to MongoDB. Start the MongoDB service, "
            "or check MONGO_URI in backend/.env."
        )
    application.run(port=5000)
