from flask import Flask, request, jsonify, render_template
import os
from werkzeug.utils import secure_filename

# --- Import our custom modules with the new OCR function ---
from ocr_utils import extract_details
from model import perform_visual_check

app = Flask(__name__,
            template_folder='../frontend',
            static_folder='../frontend')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    """Checks if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/check", methods=["POST"])
def check_aadhaar():
    """Handles file upload and orchestrates the AI and OCR checks."""
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files["file"]
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file or no file selected"}), 400

    filename = secure_filename(file.filename)
    uploads_dir = os.path.join(os.path.dirname(__file__), 'uploads')
    os.makedirs(uploads_dir, exist_ok=True)
    path = os.path.join(uploads_dir, filename)
    file.save(path)

    # 1. Perform the AI-powered visual check to see if it looks like an Aadhaar card.
    visual_result = perform_visual_check(path)

    # 2. Extract all textual details (Name, DOB, etc.) and validate the number.
    extracted_details, is_valid_checksum, ocr_error = extract_details(path)

    # 3. Combine all results into a single, structured JSON response.
    return jsonify({
        "visual_check_passed": visual_result["detected"],
        "confidence": visual_result.get("confidence", 0.0),
        "details": extracted_details,  # Pass the entire dictionary of details
        "valid_checksum": is_valid_checksum,
        "error": ocr_error or visual_result.get("error")
    })

@app.route("/")
def index():
    """Serves the main HTML page."""
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)