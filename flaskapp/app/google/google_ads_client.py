# Routes GAQL queries through the REST-based utils_ads helpers.
class GoogleAdsClientWrapper:
    def __init__(self, config):
        self.config = config
        self.account_id = config.get("account_id")

    def fetch_gaql(self, query: str):
        """Execute a GAQL query via the gRPC client."""
        if not self.account_id:
            raise ValueError("account_id required for fetch_gaql")
        from app.google.utils_ads import google_ads_query_grpc
        return google_ads_query_grpc(self.account_id, query)
