class Config:
    SWAGGER = {
        "title": "Movie Matcher API",
        "uiversion": 3,
        "specs": [
            {
                "endpoint": "swagger",
                "route": "/swagger.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
    }
    SWAGGER_UI_DISABLED = True


class DevelopmentConfig(Config):
    SWAGGER_UI_DISABLED = False
