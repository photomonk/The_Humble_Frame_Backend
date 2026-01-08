from datetime import datetime, timezone,timedelta

       
from flask import Blueprint, request, jsonify, current_app
from dotenv import load_dotenv
from twilio.rest import Client
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import os, random
import secrets,string
import jwt


auth_bp = Blueprint("auth", __name__)

load_dotenv()
# Setup serializer for tokens
serializer = URLSafeTimedSerializer(os.getenv("SECRET_KEY"))
otp_store = {}
password_store = {}

# Twilio client
client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)

import secrets
import string

def generate_password(length=12):
    characters = string.ascii_letters + string.digits +"-"
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


@auth_bp.route("/send-otp", methods=["GET"])


    
def send_otp():
    phone = request.args.get("phone")
    admin_phone = os.getenv("ADMIN_PHONE")

    if phone != admin_phone:
        return jsonify({"error": "Unauthorized phone"}), 403
     
    otp = random.randint(100000, 999999)
    otp_store[phone] = str(otp)

    try:
        client.messages.create(
            body=f"Your verification OTP is {otp}",
            from_=os.getenv("TWILIO_PHONE_NUMBER"),
            to=phone
        )
    except Exception as e:
        print("Twilio error:", e)
        return jsonify({"error": "Failed to send OTP"}), 500

    return jsonify({"message": True})


@auth_bp.route("/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    print(data)
    phone = data.get("phone")
    print(phone)
    otp = data.get("Otp")
    print(otp)
    print(int(data.get("Otp",0)))
    
    
    if otp_store.get(phone) == otp:

        token = jwt.encode({
            "exp": datetime.now(tz=timezone.utc) + timedelta(minutes=30),
            "phone": phone
            }    , os.getenv("JWT_SECRET_KEY"), algorithm="HS256")
            
         
       
        

        # token = serializer.dumps({"phone": phone})
        del otp_store[phone]
        return jsonify({"message":True,"token": token})
    
     
    return jsonify({"message":False,"error": "Invalid OTP","otp":otp_store,"you_give":data.get("otp")}), 401



# Utility function — can be imported by other blueprints
def verify_token(token):
    
    try:
        # Decode the token
        print(token)
        
        decoded = jwt.decode(token, os.getenv("JWT_SECRET_KEY"), algorithms=["HS256"])
        print(decoded)
        
        print("Token is valid. Payload:", decoded)
        return decoded.get("phone") == os.getenv("ADMIN_PHONE")
    except jwt.ExpiredSignatureError:
        print("Token has expired.")
        return False
    except jwt.InvalidTokenError:
        print("Invalid token.")
        return False





@auth_bp.route("/send-password", methods=["GET"])

def send_password():
    phone = request.args.get("phone")
    admin_phone = os.getenv("ADMIN_PHONE")

    if phone != admin_phone:
        return jsonify({"error": "Unauthorized phone"}), 403
    
    password=generate_password()
    password_store[phone] = password

   
    try:
        client.messages.create(
            body=f"Your verification password is {password}",
            from_=os.getenv("TWILIO_PHONE_NUMBER"),
            to=phone
        )
    except Exception as e:
        print("Twilio error:", e)
        return jsonify({"message":False,"error": "Failed to send password"}), 500

    return jsonify({"message": True})

@auth_bp.route("/verify-password", methods=["POST"])

def verify_password():
    data = request.json
    phone = data.get("phone")
    password = data.get("password")
    
    try:
        if password_store.get(phone) == password:
            token = jwt.encode({
    "exp": datetime.now(tz=timezone.utc) + timedelta(minutes=30),
    "phone": phone
}, os.getenv("JWT_SECRET_KEY"), algorithm="HS256")
            del password_store[phone]
            return jsonify({"message": True,"token": token})
        else:
            return jsonify({"message": False,"error": "Invalid Password"}), 401
        
    except Exception as e:
        print("Error:", e)
        return jsonify({"message": False,"error": "Internal server error"}), 500
    
    
# Utility function — can be imported by other blueprints
def verify_token_password(token):
    
    try:
        # Decode the token
        decoded = jwt.decode(token, os.getenv("JWT_SECRET_KEY"), algorithms=["HS256"])
        print("Token is valid. Payload:", decoded)
        return decoded.get("phone") == os.getenv("ADMIN_PHONE")
    except jwt.ExpiredSignatureError:
        print("Token has expired.")
        return False
    except jwt.InvalidTokenError:
        print("Invalid token.")
        return False


