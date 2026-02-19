from __future__ import annotations
from dotenv import load_dotenv
import requests
import json
import os
from typing import Dict, Any


#Get the ollama url
load_dotenv()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

#send the prompt to the llm
def ollama_generate(model: str, prompt: str, temperature: float = 0.2, timeout: int = 180)-> str:
    payload={
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature},
    }
    r=requests.post(OLLAMA_URL, json=payload, timeout=timeout)
    r.raise_for_status()
    return r.json()["response"]

#extract the json from the response, avoid extra text added by the llm
def json_extract(res_from_llm: str)-> Dict[str, Any]:
    res_from_llm = res_from_llm.strip()
    start_json = res_from_llm.find("{")
    end_json = res_from_llm.rfind("}")
    if start_json == -1 or end_json == -1 or end_json <= start_json:
        #No valid json found
        raise ValueError("No JSON object found")
    extracted_json = res_from_llm[start_json:end_json+1]
    return json.loads(extracted_json)