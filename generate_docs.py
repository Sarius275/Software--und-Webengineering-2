from main import create_app

# Flask-App erstellen
app = create_app()

# Swagger-Dokumentation generieren
with open("swagger.json", "w") as f:
    f.write(app.config["SWAGGER"]["specs"][0]["swagger"])
