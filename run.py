from app import create_app
from flask_cors import CORS

app = create_app()
CORS(app)


if __name__ == "__main__":
     print(app.url_map)
     app.run(host="0.0.0.0", port=5000, debug=True)


