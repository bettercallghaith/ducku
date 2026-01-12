from flask import Flask, request, jsonify
from your_psd_generator import generate_image
from top4top_uploader import upload_to_top4top
import traceback

API_KEY = "bettercallghaith"
PORT = 8384

app = Flask(__name__)

def check_api_key(req):
    return req.headers.get("X-API-KEY") == API_KEY

@app.route("/generate", methods=["POST"])
def generate():
    try:
        if not check_api_key(request):
            return jsonify({"error": "Unauthorized"}), 401

        data = request.get_json(force=True)
        image_url = data.get("image_url")
        headline = data.get("headline")

        if not image_url or not headline:
            return jsonify({"error": "image_url and headline are required"}), 400

        image_path, headline_lines = generate_image(image_url, headline)

        filename = headline_lines[0].replace(" ", "-") + ".png"

        with open(image_path, "rb") as f:
            upload_result = upload_to_top4top(
                file_content=f.read(),
                filename=filename
            )

        return jsonify({
            "status": "success",
            "filename": filename,
            "headline": headline_lines,
            "direct_link": upload_result["direct_link"],
            "qr_link": upload_result["qr_link"]
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
