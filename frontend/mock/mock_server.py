import json
import time
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5500",
                "http://127.0.0.1:5500",
            ]
        }
    },
)


@app.before_request
def log_request():
    body_text = request.get_data(as_text=True)
    print(f"\n>>> {request.method} {request.path}", flush=True)
    print(f"Content-Type: {request.content_type}", flush=True)

    if body_text:
        try:
            print(json.dumps(json.loads(body_text), indent=2), flush=True)
        except json.JSONDecodeError:
            print(f"Raw body: {body_text}", flush=True)


@app.after_request
def log_response(response):
    print(f"<<< Status: {response.status_code}\n", flush=True)
    return response


@app.post("/api/v1/validate")
def validate_bibtex():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("bibtex"), str):
        return jsonify({"detail": "Request body must be JSON with a string 'bibtex' field."}), 422

    bibtex = data["bibtex"].strip()
    if not bibtex:
        return jsonify({"detail": "Field 'bibtex' cannot be empty."}), 422

    # Simulate external lookup latency
    time.sleep(1.0)

    if "trigger_error" in bibtex:
        return jsonify({"detail": "Simulated server error while contacting validation sources."}), 500

    if "trigger_empty" in bibtex:
        return jsonify({"results": []})

    return jsonify(
        {
            "results": [
                {
                    "key": "vaswani2017attention",
                    "status": "correct",
                    "title": "Attention Is All You Need",
                    "author": "Vaswani, Ashish et al.",
                    "year": "2017",
                    "doi": "10.48550/arXiv.1706.03762",
                    "url": "https://arxiv.org/abs/1706.03762",
                    "missing_fields": [],
                    "suggested_bibtex": bibtex,
                    "raw_bibtex": bibtex,
                },
                {
                    "key": "he2016resnet",
                    "status": "missing_info",
                    "title": "Deep Residual Learning for Image Recognition",
                    "author": "He, Kaiming et al.",
                    "year": "2016",
                    "doi": "10.1109/CVPR.2016.90",
                    "url": "",
                    "missing_fields": ["booktitle", "pages", "doi"],
                    "suggested_bibtex": (
                        "@inproceedings{he2016resnet,\n"
                        "  author = {He, Kaiming and Zhang, Xiangyu and Ren, Shaoqing and Sun, Jian},\n"
                        "  title = {Deep Residual Learning for Image Recognition},\n"
                        "  booktitle = {IEEE Conference on Computer Vision and Pattern Recognition (CVPR)},\n"
                        "  pages = {770--778},\n"
                        "  year = {2016},\n"
                        "  doi = {10.1109/CVPR.2016.90}\n"
                        "}"
                    ),
                    "raw_bibtex": bibtex,
                },
                {
                    "key": "ghost2025hallucinated",
                    "status": "not_found",
                    "title": "Quantum-Entangled BibTeX Parsers for Zero-Latency Verification",
                    "author": "Doe, Jane and Fictional, Alan",
                    "year": "2025",
                    "doi": "",
                    "url": "",
                    "missing_fields": [],
                    "suggested_bibtex": "",
                    "raw_bibtex": bibtex,
                },
            ]
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
