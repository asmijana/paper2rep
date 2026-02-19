from __future__ import annotations
import requests
import os
from dotenv import load_dotenv
from typing import Any, Dict, List, Optional
import random
import time

load_dotenv()
SEMANTIC_URL = os.getenv("SEMANTIC_URL", "https://api.semanticscholar.org/graph/v1/paper/search")
API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY")

def _headers()-> Dict[str, str]:
    h = {"User-Agent": "simple-reader/0.1"}
    if API_KEY is not None:
        h["x-api-key"] = API_KEY
    return h

def _get_with_backoff(url: str, params: Dict[str, Any], timeout: int = 60, max_retries: int = 6, base_sleep: float = 1.0)-> requests.Response:
    last_exc : Optional[Exception] = None
    for attempt in range(max_retries+1):
        try:
            r = requests.get(url, params=params, headers=_headers(), timeout=timeout)
            if r.status_code==429:
                #Gotta retry after sometime
                retry_after = r.headers.get("Retry-After")
                if retry_after is not None:
                    sleep_s = float(retry_after)
                else:
                    sleep_s = base_sleep + (2**attempt) + random.uniform(0, 0.5)
                time.sleep(min(sleep_s, 30.0))
                continue
            if r.status_code >=500 and r.status_code <600:
                #These are server issues, try after sometime
                sleep_s = base_sleep + (2**attempt) + random.uniform(0, 0.5)
                time.sleep(min(sleep_s, 30.0))
                continue
            if r.status_code >= 400:
                # include response body because Semantic Scholar usually explains the bad param
                raise requests.HTTPError(
                    f"HTTP {r.status_code} for {r.url}\nResponse body:\n{r.text}",
                    response=r
                )
            r.raise_for_status()
            return r
        except Exception as e:
            last_exc = e
    raise last_exc if last_exc else RuntimeError("Request failed without exception")

def semantic_scholar_search(query: str, limit: int = 20)-> List[Dict[str, Any]]:
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,year,url,abstract,externalIds",
    }

    response = _get_with_backoff(SEMANTIC_URL, params=params, timeout=60)

    return response.json().get("data", [])