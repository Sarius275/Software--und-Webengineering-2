class StreamingProviderRequestModel:
    def __init__(
        self,
        provider_id: int,
        provider_name: str,
        logo_path: str,
        display_priority: int = 0,
    ):
        self.provider_id = provider_id
        self.provider_name = provider_name
        self.logo_path = logo_path
        self.display_priority = display_priority
