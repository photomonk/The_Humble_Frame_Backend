from flask import Blueprint, request, jsonify

# Reuse auth utilities
from auth.routes import verify_token_password, serializer

password_checker_bp = Blueprint("password_checker", __name__)


@password_checker_bp.route("/password-check", methods=["POST"])
def password_check():
    """Accepts JSON { "token": "..." } or { "token_password": "..." } and returns
    whether the token is valid for the admin phone. On success returns admin: true and
    the phone number contained in the token so the React app can grant admin rights.
    """
    data = request.get_json(silent=True) or {}
    token = data.get("token") or data.get("token_password")
    if not token:
        return jsonify({"error": "Missing token"}), 400

    try:
        valid = verify_token_password(token)
    except Exception:
        valid = False

    if not valid:
        return jsonify({"admin": False}), 401

    # token is valid — decode payload to return phone (helps frontend assert identity)
    try:
        payload = serializer.loads(token)
        phone = payload.get("phone")
    except Exception:
        phone = None

    return jsonify({"admin": True, "phone": phone}), 200
