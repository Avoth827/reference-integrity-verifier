from flask import request, jsonify, current_app

from app.services.bibtex_parser import parse_bibtex
from app.services.doi_checker import check_doi
from app.services.url_scraper import scrape_url
from app.services.keyword_search import search_by_keywords
from app.services.metadata_comparison import compare_metadata


def register_routes(app):

    @app.get("/api")
    def home():
        return jsonify({
            "message": "Reference Integrity Verifier API is running"
        })

    @app.get("/")
    def index():
        return current_app.send_static_file("index.html")


    @app.post("/api/validate")
    def validate_references():

        bibtex = ""

        if request.is_json:
            data = request.get_json()
            bibtex = data.get("bibtex", "") if data else ""

        elif "file" in request.files:
            file = request.files["file"]

            try:
                bibtex = file.read().decode("utf-8")
            except UnicodeDecodeError:
                return jsonify({"detail": "Uploaded file must use UTF-8 encoding"}), 400

        if not bibtex.strip():
            return jsonify({"detail": "No BibTeX content provided"}), 400

        try:
            references = parse_bibtex(bibtex)

            if not references:
                return jsonify({"detail": "No valid BibTex references found"}), 400

            results = []

            for reference in references:

                retrieved = None

                if reference.get("doi"):
                    retrieved = check_doi(reference["doi"])

                elif reference.get("url"):
                    retrieved = scrape_url(reference["url"])

                else:
                    retrieved = search_by_keywords(
                        reference.get("title"),
                        reference.get("author"),
                        reference.get("year")
                    )

                comparison = compare_metadata(reference, retrieved)

                # this dictionary is here because the names in the frontend and backend do not match
                status_mapping = {
                    "Verified": "correct",
                    "Incomplete": "missing_info",
                    "Not Found": "not_found",
                    "Possible Match": "possible_match"
                }

                results.append({
                    **reference,
                    **comparison,
                    "status": status_mapping[comparison["status"]]
                })

            return jsonify({
                "total_references": len(results),
                "results": results
            })

        except Exception as error:
            return jsonify({"detail": str(error)}), 400
