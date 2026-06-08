from pydantic import BaseModel
from typing import List, Optional


class QuestionInput(BaseModel):
    question: str
    model_key: str = "camembert"  # camembert | e5
    k: int = 4

    class Config:
        json_schema_extra = {
            "example": {
                "question": "Quel est le délai de notification RGPD ?",
                "model_key": "camembert",
                "k": 4
            }
        }


class Citation(BaseModel):
    reference:  str
    doc_name:   str
    type:       str
    article:    Optional[int]
    titre:      str
    page:       int


class QuestionOutput(BaseModel):
    question:  str
    response:  str
    citations: List[Citation]
    warnings:  List[str]
    model_key: str