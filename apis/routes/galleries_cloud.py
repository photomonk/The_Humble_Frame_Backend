from flask import Blueprint, request, jsonify
import os,hashlib, time

from auth.routes import verify_token
import cloudinary

cloudinary_bp = Blueprint("galleries_cloud", __name__)

@cloudinary_bp.route("/get-signature", methods=["GET"])
def get_signature():
    token = request.headers.get("Authorization")
    print(token)

    if not token or not verify_token(token):
        return jsonify({"error": "Authentication required"}), 401

    folder_1 = request.args.get("folder") 

    timestamp = int(time.time())
    api_secret = os.getenv("CLOUDINARY_API_SECRET")
    
    params_to_sign = {

        "folder": folder_1,
        "timestamp": timestamp,
        "upload_preset": os.getenv("PRESET_NAME")
    }
    sign_str = "&".join([f"{k}={v}" for k, v in sorted(params_to_sign.items())])

    signature = hashlib.sha1((f"{sign_str}{api_secret}").encode("utf-8")).hexdigest()
    
    print(signature)

    return jsonify({
        "message": True,
        "admin_verify": True,
        "timestamp": timestamp,
        "signature": signature,
        "api_key": os.getenv("CLOUDINARY_API_KEY"),
        "cloud_name": os.getenv("CLOUDINARY_CLOUD_NAME"),
        "preset_name": os.getenv("PRESET_NAME"),
        "folder": folder_1
    })
