from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from app import assess_attention

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)  # 允许跨域请求，解决非 localhost/端口转发场景下前端无法访问 /api/assess


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/assess")
def assess():
    payload = request.get_json(force=True, silent=True) or {}
    result = assess_attention(payload)
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
