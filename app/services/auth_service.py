from flask import Flask, jsonify, request, make_response
from functools import wraps

import jwt
import datetime

from app.models import User

app = Flask(__name__)
app.config["SECRET_KEY"] = "your_secret_key"


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.args.get("token")
        if not token:
            return jsonify({"message": "Token is missing!"}), 403

        try:
            payload = jwt.decode(
                token, app.config["SECRET_KEY"], algorithms=["HS256"], verify_exp=True
            )
            current_user = User.query.filter_by(email=payload["email"]).first()
            if not current_user:
                return jsonify({"message": "User not found!"}), 404

        except jwt.ExpiredSignatureError:
            print("Token expired")
            return jsonify({"message": "Token has expired!"}), 401
        except Exception as e:
            print(f"Error decoding token: {str(e)}")
            return jsonify({"message": "Invalid token!"}), 403
        return f(current_user, *args, **kwargs)

    return decorated


@app.route("/unprotected")
def unprotected():
    return jsonify({"message": "This is an unprotected route!"})


@app.route("/protected", methods=["GET"])
@token_required
def protected():
    return jsonify({"message": "This is an protected route!"})


@app.route("/login", methods=["POST"])
def login():
    auth = request.json

    if not auth or "username" not in auth or "password" not in auth:
        return make_response("Could not verify", 400)

    user = User.query.filter_by(username=auth["username"]).first()

    if not user:
        return make_response(
            "Could not verify",
            401,
            {"WWW-Authenticate": 'Basic realm="Login required"'},
        )

    if not user.check_password(auth["password"]):
        return make_response(
            "Could not verify",
            401,
            {"WWW-Authenticate": 'Basic realm="Login required"'},
        )

    token = jwt.encode(
        {
            "user": auth["username"],
            "exp": datetime.datetime.now(datetime.timezone.utc)
            + datetime.timedelta(seconds=30),
        },
        app.config["SECRET_KEY"],
        algorithm="HS256",
    )

    return jsonify({"token": token})
