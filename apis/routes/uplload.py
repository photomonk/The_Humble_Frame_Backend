import json
from flask import Blueprint, request, jsonify, send_from_directory, current_app
import os
from PIL import Image
from utiliity.crypt_util import encrypt_string, decrypt_string

gallery_upload_bp = Blueprint("gallery", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# 📌 Upload API
@gallery_upload_bp.route("/upload/<gallery_name>", methods=["POST"])
def upload_image(gallery_name):
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        # Ensure gallery folder exists
        folder_path = os.path.join(current_app.config["GALLERIES_DIR"], gallery_name)
        os.makedirs(folder_path, exist_ok=True)

        # Validate image
        try:
            Image.open(file).verify()
        except Exception:
            return jsonify({"error": "Invalid image"}), 400

        # Get last index from global_last_index.json
        index_file = os.path.join(current_app.config["GALLERIES_DIR"], "global_last_index.json")
        if os.path.exists(index_file):
            with open(index_file, "r") as f:
                gallery_indices = json.load(f)
            index = gallery_indices.get(gallery_name, 0) + 1
        else:
            index = 1

        # Rename file using last index
        ext = file.filename.rsplit(".", 1)[1].lower()
        new_filename = f"{gallery_name}_img_{index}.{ext}"

        # Save
        save_path = os.path.join(folder_path, new_filename)
        file.save(save_path)

        # Update index in global_last_index.json
        gallery_indices[gallery_name] = index
        with open(index_file, "w") as f:
            json.dump(gallery_indices, f, indent=2)

        # Encrypt token (gallery_name/new_filename)
        token = encrypt_string(f"{gallery_name}/{new_filename}")

        return jsonify({"message": "Upload successful", "image": f"/api/gallery/image/{token}", "index": index}), 201
    
    return jsonify({"error": "Invalid file format"}), 400

# 📁 Delete API
@gallery_upload_bp.route("/delete/<gallery_name>/<filename>", methods=["DELETE"])
def delete_image(gallery_name, filename):
    folder_path = os.path.join(current_app.config["GALLERIES_DIR"], gallery_name)
    file_path = os.path.join(folder_path, filename)
    if not os.path.exists(file_path):
        return jsonify({"error": "File not found"}), 404
    try:
        os.remove(file_path)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    # Resequence remaining files
    images = [f for f in os.listdir(folder_path) if f.lower().endswith((".jpg", ".jpeg", ".png", ".gif"))]
    for idx, img in enumerate(sorted(images), start=1):
        ext = img.split('.')[-1]
        new_name = f"{gallery_name}_img_{idx}.{ext}"
        old_path = os.path.join(folder_path, img)
        new_path = os.path.join(folder_path, new_name)
        if img != new_name:
            os.rename(old_path, new_path)
    return jsonify({"message": "File deleted and files resequenced", "total": len(images)}), 200


