from flask import Flask, jsonify, request, make_response
from functools import wraps
import jwt
import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.args.get('token')
        if not token:
            return jsonify({'message': 'Token is missing!'}), 403

        try:
            # Decode token and print debug information
            decoded = jwt.decode(token, app.config['SECRET_KEY'],
                                 algorithms=["HS256"], verify_exp=True)

            return f(*args, **kwargs)

        except jwt.ExpiredSignatureError:
            print("Token expired")
            return jsonify({'message': 'Token has expired!'}), 401
        except Exception as e:
            print(f"Error decoding token: {str(e)}")
            return jsonify({'message': 'Invalid token!'}), 403

    return decorated


@app.route('/unprotected')
def unprotected():
    return jsonify({'message': 'This is an unprotected route!'})


@app.route('/protected')
@token_required
def protected():
    return jsonify({'message': 'This is an protected route!'})


@app.route('/login')
def login():
    auth = request.authorization

    if auth and auth.username == 'admin' and auth.password == '321':
        token = jwt.encode({'user': auth.username, 'exp': datetime.datetime.now(datetime.timezone.utc)
                                                          + datetime.timedelta(seconds=30)}, app.config['SECRET_KEY'],
                           algorithm='HS256')

        return jsonify({'token': token})

    return make_response('Could not verify', 401, {'WWW-Authenticate': 'Basic realm="Login required"'})


if __name__ == "__main__":
    app.run(debug=True)
