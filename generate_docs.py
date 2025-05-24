import json
import os
from loguru import logger

os.environ["GENERATING_DOCS"] = "true"

from app import create_app

OUTPUT_DIR = "public/"
SWAGGER_FILE = "swagger.json"
HTML_FILE = "index.html"

app = create_app()
with app.test_client() as client:
    response = client.get("/swagger.json")
    if response.status_code == 200:
        swagger_data = response.json
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        # Speichere swagger.json
        swagger_path = os.path.join(OUTPUT_DIR, SWAGGER_FILE)
        with open(swagger_path, "w", encoding="utf-8") as f:
            json.dump(swagger_data, f, ensure_ascii=False, indent=4)
        logger.info(f"Swagger documentation saved to {swagger_path}")

        # Generiere index.html
        html_content = """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>MovieMatcher API Docs</title>
    <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist/swagger-ui.css" />
  </head>
  <body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist/swagger-ui-bundle.js"></script>
    <script>
      window.onload = () => {
        SwaggerUIBundle({
          url: "swagger.json",
          dom_id: "#swagger-ui",
        });
      };
    </script>
  </body>
</html>"""
        html_path = os.path.join(OUTPUT_DIR, HTML_FILE)
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        logger.info(f"HTML documentation saved to {html_path}")
    else:
        logger.error(f"Failed to fetch swagger.json: {response.status_code}")
