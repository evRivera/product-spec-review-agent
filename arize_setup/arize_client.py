import os
from arize import ArizeClient


def get_arize_client() -> ArizeClient:
    return ArizeClient(api_key=os.environ["ARIZE_API_KEY"])
