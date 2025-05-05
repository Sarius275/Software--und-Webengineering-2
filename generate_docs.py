import json
from app import create_app

app = create_app()
with app.test_client() as client:
    response = client.get("/swagger.json")
    if response.status_code == 200:
        with open("swagger.json", "w") as f:
            json.dump(response.get_json(), f, indent=2)
    else:
        raise RuntimeError("Swagger export failed.")
