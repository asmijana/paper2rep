from __future__ import annotations
from pydantic import BaseModel
from typing import Optional
class EvidenceRow(BaseModel):
    #core stuff
    title: str
    year: Optional[int]
    doi: Optional[str]
    url: Optional[str]
    material: Optional[str]
    key_claim: Optional[str]
    evidence_text: Optional[str]


