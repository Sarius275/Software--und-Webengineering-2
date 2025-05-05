from flasgger import Swagger
from flask import Flask

app = Flask(__name__)
Swagger(app)

with open("swagger.json", "w") as f:
    f.write(app.config["SWAGGER"]["specs"][0]["swagger"])
