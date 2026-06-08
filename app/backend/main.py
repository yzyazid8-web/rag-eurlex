import os
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Chemin absolu vers src/
ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

print(f"ROOT         : {ROOT}")
print(f"src path     : {ROOT / 'src'}")
print(f"Working dir  : {os.getcwd()}")

from generation import ask
from schemas import QuestionInput, QuestionOutput

app = FastAPI(
    title="RAG Juridique Européen",
    description="API Q&A sur les règlements européens — RGPD, AI Act, DSA, DMA, NIS2",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message":       "RAG Juridique Européen API v2.0",
        "corpus":        ["RGPD", "AI Act", "DSA", "DMA", "NIS2"],
        "default_model": "camembert",
        "docs":          "/docs"
    }


@app.get("/health")
def health():
    return {
        "status":        "ok",
        "default_model": "camembert",
        "evaluation":    {
            "camembert_context_recall": 0.934,
            "e5_context_recall":        0.833,
        }
    }


@app.post("/ask", response_model=QuestionOutput)
def ask_question(payload: QuestionInput):
    """
    Pose une question sur les règlements européens.
    Retourne la réponse avec citations et sources.
    """
    try:
        result = ask(
            question  = payload.question,
            model_key = payload.model_key,
            k         = payload.k,
            verbose   = False
        )

        # Debug
        print(f"\n=== Citations brutes ({len(result['citations'])}) ===")
        for c in result["citations"]:
            print(f"  {c}")

        # Normaliser les citations
        citations = []
        for c in result["citations"]:
            try:
                citations.append({
                    "reference": str(c.get("reference", "")),
                    "doc_name":  str(c.get("doc_name", "")),
                    "type":      str(c.get("type", "article")),
                    "article":   c.get("article"),
                    "titre":     str(c.get("titre", "")),
                    "page":      int(c.get("page", 0)) if c.get("page") not in [None, "?"] else 0,
                })
            except Exception as e:
                print(f"  Erreur normalisation : {e} — {c}")

        return QuestionOutput(
            question  = payload.question,
            response  = result["response"],
            citations = citations,
            warnings  = result.get("warnings", []),
            model_key = payload.model_key,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/corpus")
def get_corpus():
    """Retourne les informations sur le corpus indexé."""
    return {
        "documents": [
            {"name": "RGPD",   "description": "Règlement Général sur la Protection des Données", "articles": 99},
            {"name": "AI_ACT", "description": "Règlement sur l'Intelligence Artificielle",        "articles": 113},
            {"name": "DSA",    "description": "Digital Services Act",                             "articles": 93},
            {"name": "DMA",    "description": "Digital Markets Act",                              "articles": 54},
            {"name": "NIS2",   "description": "Directive Cybersécurité NIS2",                     "articles": 46},
        ],
        "total_chunks":    2633,
        "embedding_model": "CamemBERT Large (sélectionné via évaluation DeepEval)",
    }