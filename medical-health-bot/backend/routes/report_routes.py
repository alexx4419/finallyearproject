from flask import Blueprint, request, jsonify
from services.report_service import extract_text_from_file, analyze_report_text
import os

report_bp = Blueprint('report', __name__)

UPLOAD_FOLDER = "backend/uploads"
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "bmp", "tiff", "txt"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@report_bp.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if not file.filename or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Allowed: PDF, PNG, JPG, TXT"}), 400

    # Save file safely
    safe_name = "".join(c for c in file.filename if c.isalnum() or c in ".-_")
    filepath = os.path.join(UPLOAD_FOLDER, safe_name)
    file.save(filepath)

    # Extract text immediately
    extracted_text = extract_text_from_file(filepath)

    return jsonify({
        "message": "File uploaded successfully",
        "file_path": filepath,
        "file_name": safe_name,
        "extracted_text": extracted_text,
        "text_length": len(extracted_text)
    })


@report_bp.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json() or {}
    text = data.get("text", "")
    file_path = data.get("file_path", "")

    # If file_path provided and text is empty/sample, extract from file
    if file_path and (not text or text == "sample"):
        if os.path.exists(file_path):
            text = extract_text_from_file(file_path)

    if not text:
        return jsonify({"error": "No report text provided"}), 400

    result = analyze_report_text(text)
    return jsonify(result)


@report_bp.route("/upload-and-analyze", methods=["POST"])
def upload_and_analyze():
    """Single endpoint: upload file + extract + analyze"""
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files["file"]
        if not file.filename or not allowed_file(file.filename):
            return jsonify({"error": "Invalid file type. Allowed: PDF, PNG, JPG, TXT"}), 400

        # Check file size (max 10MB)
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if file_size > 10 * 1024 * 1024:  # 10MB
            return jsonify({"error": "File too large. Maximum size is 10MB"}), 400

        # Generate safe filename with timestamp
        import time
        timestamp = int(time.time())
        name_part = "".join(c for c in file.filename if c.isalnum() or c in ".-_")
        safe_name = f"{timestamp}_{name_part}"
        filepath = os.path.join(UPLOAD_FOLDER, safe_name)
        
        # Save file
        file.save(filepath)

        # Extract and analyze
        extracted_text = extract_text_from_file(filepath)
        
        if not extracted_text or len(extracted_text.strip()) < 10:
            return jsonify({
                "error": "Could not extract readable text from the file",
                "extracted_text": extracted_text[:200] if extracted_text else ""
            }), 400

        analysis = analyze_report_text(extracted_text)

        # Clean up file after processing
        try:
            os.remove(filepath)
        except:
            pass

        return jsonify({
            "status": "success",
            "file_name": file.filename,
            "extracted_text": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text,
            **analysis
        })

    except Exception as e:
        return jsonify({
            "error": f"Processing failed: {str(e)}",
            "status": "error"
        }), 500