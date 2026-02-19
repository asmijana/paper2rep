import re
from pathlib import Path
from typing import Optional

def get_dedupe_key(title:str, doi: Optional[str])-> str:
    if doi:
        return doi.lower().strip()
    t = re.sub(r"\W+", "", (title or "").lower())
    return t[:80]

def ensure_path(path2dir: str | Path) -> Path:
    path2dir = Path(path2dir)
    path2dir.mkdir(parents=True, exist_ok=True)
    return path2dir