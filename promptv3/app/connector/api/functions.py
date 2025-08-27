"""
functions.py

This is an example of how you can use the Python SDK's built-in Function connector to easily write Python code.
When you add a Python Lambda connector to your Hasura project, this file is generated for you!

In this file you'll find code examples that will help you get up to speed with the usage of the Hasura lambda connector.
If you are an old pro and already know what is going on you can get rid of these example functions and start writing your own code.
"""
import os
import requests
from typing import Optional, List
from hasura_ndc import start
from hasura_ndc.function_connector import FunctionConnector
from pydantic import BaseModel, field_validator

connector = FunctionConnector()

PFAC_BASE_URL = os.getenv("PFAC_BASE_URL", "http://104.131.160.211")  # override via env if needed
AUTH_HEADER = os.getenv("PFAC_AUTHORIZATION")  # e.g., "Bearer <token>"

def _headers():
    return {"Authorization": AUTH_HEADER} if AUTH_HEADER else {}

def _split_list(v):
    # Accept list/str/None → return List[str]
    if v is None or v == "":
        return []
    if isinstance(v, list):
        return [s.strip() for s in v if s is not None and str(s).strip() != ""]
    if isinstance(v, str):
        # handle both ';' and ',' separators defensively
        parts = [p.strip() for p in v.replace(",", ";").split(";")]
        return [p for p in parts if p]
    return [str(v).strip()]

class SDNRecord(BaseModel):
    id: str
    schema: Optional[str] = None
    name: str
    aliases: List[str] = []
    countries: List[str] = []
    sanctions: List[str] = []
    dataset: Optional[str] = None
    first_seen: Optional[str] = None
    last_seen: Optional[str] = None
    last_change: Optional[str] = None

    # Coerce string fields into lists before validation
    @field_validator("aliases", "countries", "sanctions", mode="before")
    @classmethod
    def _coerce_lists(cls, v):
        return _split_list(v)

@connector.register_query
def get_sdn(name: str) -> List[SDNRecord]:
    """Call your public API and return typed records."""
    url  = f"{PFAC_BASE_URL.rstrip('/')}/getsdn"
    resp = requests.get(url, params={"name": name}, headers=_headers(), timeout=20)
    resp.raise_for_status()
    rows = resp.json()  # expect list[dict]
    q = name.lower()

    out: List[SDNRecord] = []
    for r in rows:
        if q in (r.get("name", "").lower()):
            out.append(SDNRecord(**r))
    return out[:200]

if __name__ == "__main__":
    start(connector)
