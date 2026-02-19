from __future__ import annotations
from .llm import ollama_generate, json_extract
from .semantic_search_tool import semantic_scholar_search
from tqdm import tqdm
from typing import List, Dict, Any
from .schemas import EvidenceRow
from .misc import get_dedupe_key

EXTRACT_PROMPT = """ You are an information extraction system. You must extract fields from the provided paper abstract and metadata.
Return only a single JSON object (no markdown, no commentary) with these keys:
query, title, year, doi, url, material, key_claim, and evidence_text
Rules:
- evidence_text should be a short quote-like snippet (<=40 words) from the abstract that supports the key claim. If none, set null
INPUT:
Query: {query}
Title: {title}
Year: {year}
DOI: {doi}
URL: {url}
Abstract: {abstract}
"""

RETRY_PROMPT = """
Your last output was invalid JSON or violated the schema. Fix it. Return only the JSON object. No extra text. 
Validation error: {error}
Original input: {input}
"""

def extract_row(model: str, query: str, paper: Dict[str, Any], max_retries: int=2)-> EvidenceRow:
    input_blurb = EXTRACT_PROMPT.format(
        query = query,
        title = paper.get("title"),
        year = paper.get("year"),
        doi = (paper.get("externalIds") or {}).get("DOI"),
        url = paper.get("url"),
        abstract = paper.get("abstract") or ""
    )
    last_err : Exception | None = None
    
    for attempt in range(max_retries+1):
        try:
            if attempt == 0:
                output = ollama_generate(model=model, prompt=input_blurb)
            else:
                retry_blurb = RETRY_PROMPT.format(
                    error = last_err,
                    input = input_blurb
                )
                output = ollama_generate(model=model, prompt=retry_blurb)
            output2 = json_extract(output)
            output2.setdefault("query", query)
            row = EvidenceRow(**output2)
            return row
        except Exception as e:
            last_err = e
    raise last_err if last_err else RuntimeError("Unknown extraction error")


def paper_processing_agent(
    query : str,
    topk : int,
    model : str,
    target : int,
)-> List[EvidenceRow]:
    
    papers = semantic_scholar_search(query=query, limit=topk) #all papers obtained
    rejected = 0
    rows : List[EvidenceRow] = []
    seen = set()
    for p in tqdm(papers, desc="processing papers"): 
        title = p.get("title") or ""
        abstract = p.get("abstract") or ""
        if len(abstract)<=50:
            continue
        key = get_dedupe_key(title, p.get("doi"))
        if key in seen:
            continue
        seen.add(key)
        try:
            row = extract_row(model=model, query=query, paper=p)
            rows.append(row)
        except Exception:
            rejected +=1
        if len(rows) >= target:
            break
    return rows

def briefing_agent(
        model : str,
        rows : List[EvidenceRow]
)-> str:
    PROMPT = """
    Write a concise research briefing in markdown using the extracted evidence rows. Do not invent facts. Use only provided information.
    1. Given an executive summary
    2. List the top materials

    Input: Evidence rows
    {rows_given}
    """

    POLISH_PROMPT = """
    Polish the markdown briefing for clarity and style. Do not add new claims or citations. Only rewrite for clarity.
    {rough}
    """
    PROMPT2 = PROMPT.format(
        rows_given = "\n".join([r.model_dump_json() for r in rows])
    )

    output = ollama_generate(model=model, prompt=PROMPT2, temperature=0.2)
    POLISH_PROMPT2 = POLISH_PROMPT.format(rough = output)
    polished_output = ollama_generate(model=model, prompt=POLISH_PROMPT2, temperature=0.3)
    return polished_output