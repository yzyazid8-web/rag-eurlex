import shutil
from pathlib import Path
from typing import List
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

import sys
sys.path.insert(0, str(Path(__file__).parent))
from chunking import build_corpus

# Chemins des deux bases ChromaDB
CHROMA_ROBERTA = Path("chroma_db_roberta")
CHROMA_E5 = Path("chroma_db_e5")

# Modèles d'embedding
MODELS = {
    "camembert": {
        "name":        "dangvantuan/sentence-camembert-large",
        "chroma_path": Path("chroma_db_camembert"),
        "description": "CamemBERT Large — français, similarité sémantique"
    },
    "e5": {
        "name":        "intfloat/multilingual-e5-large",
        "chroma_path": Path("chroma_db_e5"),
        "description": "Multilingual E5 Large — SOTA multilingue"
    },
}

def load_embedding_model(model_name: str) -> HuggingFaceEmbeddings:
    """Charge un modèle d'embedding HuggingFace."""
    print(f"  Chargement du modèle : {model_name}...")
    return HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


def index_corpus(
    docs: List[Document],
    embedding_model: HuggingFaceEmbeddings,
    chroma_path: Path,
    batch_size: int = 100
) -> Chroma:
    """Indexe le corpus dans ChromaDB par batches."""

    # Supprimer la base existante
    if chroma_path.exists():
        shutil.rmtree(chroma_path)
        print(f"Base existante supprimée : {chroma_path}")

    print(f"Indexation de {len(docs)} chunks...")
    vectorstore = None
    total = len(docs)

    for i in range(0, total, batch_size):
        batch = docs[i:i + batch_size]
        batch_num = i // batch_size + 1
        n_batches = (total + batch_size - 1) // batch_size

        if vectorstore is None:
            vectorstore = Chroma.from_documents(
                documents=batch,
                embedding=embedding_model,
                persist_directory=str(chroma_path)
            )
        else:
            vectorstore.add_documents(batch)

        print(f"Batch {batch_num}/{n_batches}"
              f"{min(i + batch_size, total)}/{total} chunks indexés")

    print(f"{vectorstore._collection.count()} chunks dans ChromaDB")
    return vectorstore


if __name__ == "__main__":
    import sys

    # Construire le corpus une seule fois
    print("Construction du corpus")
    docs = build_corpus(max_size=800)

    # Filtrer les chunks trop petits
    docs = [d for d in docs if len(d.page_content) > 20]
    print(f"Corpus final : {len(docs)} chunks\n")

    # Choisir quel modèle indexer
    # Par défaut on indexe les deux - peut prendre 20-40 min sur CPU
    models_to_index = sys.argv[1:] if len(sys.argv) > 1 else ["roberta", "e5"]

    for model_key in models_to_index:
        if model_key not in MODELS:
            print(f"Modèle inconnu : {model_key}")
            continue

        model_info = MODELS[model_key]
        print(f"Indexation avec {model_info['description']}")

        embedding = load_embedding_model(model_info["name"])
        index_corpus(docs, embedding, model_info["chroma_path"])

        print(f"{model_key} indexé dans {model_info['chroma_path']}\n")

    print("Indexation terminée")