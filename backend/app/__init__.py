from flask import Flask
from flask_cors import CORS
from pathlib import Path


def create_app():
    frontend_dir = Path(__file__).resolve().parents[2] / "frontend"

    app = Flask(
        __name__,
        static_folder=str(frontend_dir),
        static_url_path=""
    )

    CORS(app, resources={
        r"/api/.*": {
            "origins": [
                "http://localhost:5500",
                "http://127.0.0.1:5500"
            ]
        }
    })

    from app.routes import register_routes
    register_routes(app)

    return app
