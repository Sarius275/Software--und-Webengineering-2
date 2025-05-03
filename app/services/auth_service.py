from datetime import timedelta

from flask import Flask, jsonify, request

from flask_jwt_extended import (
    create_access_token,
    get_jwt_identity,
    jwt_required,
    JWTManager,
)

from dotenv import load_dotenv
import os

app = Flask(__name__)

load_dotenv()

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)

if not app.config["JWT_SECRET_KEY"]:
    raise ValueError("JWT_SECRET_KEY is not set in environment variables")
jwt = JWTManager(app)


@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"msg": "Invalid JSON payload"}), 400
    except Exception:
        return jsonify({"msg": "Invalid JSON payload"}), 400

    username = request.json.get("username", None)
    password = request.json.get("password", None)

    if not username or not password:
        return jsonify({"msg": "Username and password are required"}), 400

    # ToDo: Replace with actual user authentication logic
    if username != "test" or password != "test":
        return jsonify({"msg": "Bad username or password"}), 401

    # ToDo: Replace username with user ID in production
    access_token = create_access_token(identity=username)
    return jsonify(access_token=access_token)


@app.route("/protected", methods=["GET"])
@jwt_required()
def protected():
    current_user = get_jwt_identity()
    return jsonify(logged_in_as=current_user), 200


if __name__ == "__main__":
    app.run()
