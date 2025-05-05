import json
import os
from app import create_app
from loguru import logger

OUTPUT_DIR = "public/docs"
OUTPUT_FILE = "swagger.json"

app = create_app()
with app.test_client() as client:
    response = client.get("/swagger.json")
    if response.status_code == 200:
        swagger_data = response.json
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(swagger_data, f, ensure_ascii=False, indent=4)
        logger.info(f"Swagger documentation saved to {output_path}")
    else:
        logger.error(f"Failed to fetch swagger.json: {response.status_code}")
