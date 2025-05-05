import json
from app import create_app
from loguru import logger

app = create_app()
with app.test_client() as client:
    response = client.get("/swagger.json")
    if response.status_code == 200:
        with open("swagger.json", "w") as f:
            json.dump(response.get_json(), f, indent=2)
    else:
        logger.error(
            "Swagger export failed!\nStatus: {status}\nData: {data}",
            status=response.status_code,
            data=response.data.decode("utf-8")
            if hasattr(response.data, "decode")
            else response.data,
        )
        raise RuntimeError("Swagger export failed.")
