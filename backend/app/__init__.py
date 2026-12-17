from flask import Flask
from pathlib import Path

def create_app():
    frontend_dir = Path(__file__).resolve().parents[2] / "frontend"

    app = Flask(
        __name__,
        static_folder=str(frontend_dir),
        static_url_path=""
    )

    from app.routes import register_routes
    register_routes(app)
    return app
