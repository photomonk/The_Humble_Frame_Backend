from flask import Flask 
from flask_cors import CORS


from apis.routes.galleryfetch import gall_fetch_bp

# from apis.routes.galleries import gallery_bp
from auth.routes import auth_bp
# from apis.routes.uplload import gallery_upload_bp 
from apis.routes.galleries_cloud import cloudinary_bp 
from apis.routes.password_checker import password_checker_bp
#from api.routes.img_details import img_details_bp
from instance.config import Config
import os

def create_app():
    app=Flask(__name__,instance_relative_config=True)
    CORS(app)
    app.config.from_object(Config)

    # app.register_blueprint(gallery_bp, url_prefix='/api/gallery')
    #app.register_blueprint(img_details_bp, url_prefix='/api/img-details')
    # app.register_blueprint(gallery_upload_bp, url_prefix='/api/admin')
    
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(cloudinary_bp, url_prefix='/api/upload')
    app.register_blueprint(password_checker_bp, url_prefix='/api/password')
    app.register_blueprint(gall_fetch_bp, url_prefix='/api/gallery-fetch')
    

    return app