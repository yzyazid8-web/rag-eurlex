import sys
from pathlib import Path
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

sys.path.insert(0, str(Path(__file__).parent))

# Chemins absolus — indépendants du working directory
ROOT = Path(__file__).parent.parent
CHROMA_CAMEMBERT = ROOT / "chroma_db_camembert"
CHROMA_E5 = ROOT / "chroma_db_e5"

# Prompt RAG 
PROMPT_TEMPLATE = """Tu es un expert juridique spécialisé dans les règlements européens.
Réponds à la question en te basant UNIQUEMENT sur le contexte fourni ci-dessous.
Si la réponse n'est pas dans le contexte, réponds exactement : "Cette information n'est pas dans les documents fournis."

RÈGLES STRICTES :
- Les balises entre crochets comme [RGPD — Article 33...] indiquent la source.
  Reformule TOUJOURS en langage naturel :
  [RGPD — Article X...]   → "Article X du RGPD"
  [AI_ACT — Article X...] → "Article X de l'AI Act"
  [DSA — Article X...]    → "Article X du DSA"
  [DMA — Article X...]    → "Article X du DMA"
  [NIS2 — Article X...]   → "Article X du NIS2"
- Ne JAMAIS reproduire les crochets [...] dans ta réponse
- Ne JAMAIS attribuer un article à un règlement différent de sa source
- Ne JAMAIS confondre un considérant avec un article
  (les considérants sont numérotés (1), (2)... et donnent le contexte,
   les articles sont les obligations légales)
- Sois précis, concis et factuel

CONTEXTE :
{context}

QUESTION : {question}

RÉPONSE (langage naturel, citations correctes) :"""


def load_vectorstore(model_key: str = "camembert") -> Chroma:
    """
    Charge une base ChromaDB.
    Par défaut : CamemBERT — sélectionné sur base de l'évaluation DeepEval
    (context recall 0.93 vs 0.83 pour E5-large sur corpus juridique français)
    """
    if model_key == "e5":
        model_name = "intfloat/multilingual-e5-large"
        chroma_path = CHROMA_E5
    else:
        model_name = "dangvantuan/sentence-camembert-large"
        chroma_path = CHROMA_CAMEMBERT

    embeddings = HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    return Chroma(
        persist_directory=str(chroma_path),
        embedding_function=embeddings
    )


def format_context(docs: list) -> str:
    """Formate les chunks pour le contexte LLM."""
    return "\n\n---\n\n".join([doc.page_content for doc in docs])


def get_citations(docs: list) -> list:
    """Extrait les citations uniques des chunks récupérés."""
    citations = []
    seen = set()

    for doc in docs:
        meta = doc.metadata
        key = f"{meta['doc_name']}_{meta.get('article_num', '')}"
        if key not in seen:
            seen.add(key)
            chunk_type = meta.get("chunk_type", "article")
            if chunk_type == "article":
                ref = (f"{meta['doc_name']} — "
                       f"Article {meta.get('article_num', '?')} : "
                       f"{meta.get('article_title', '')}")
            else:
                ref = f"{meta['doc_name']} — {meta.get('article_title', '')}"

            citations.append({
                "reference": ref,
                "doc_name": meta["doc_name"],
                "type": chunk_type,
                "article": meta.get("article_num"),
                "titre": meta.get("article_title", ""),
                "page": meta.get("page_start", "?"),
            })

    return citations


def validate_citations(response: str, citations: list) -> list:
    """
    Vérifie que les articles cités dans la réponse
    correspondent aux sources récupérées.
    """
    doc_labels = {
        "RGPD": ["RGPD"],
        "AI_ACT": ["AI Act", "l'AI Act", "AI_ACT", "l'IA"],
        "DSA": ["DSA"],
        "DMA": ["DMA"],
        "NIS2": ["NIS2"],
    }

    warnings = []
    for citation in citations:
        doc_name = citation["doc_name"]
        article = citation.get("article")
        if article and str(article) in response:
            labels = doc_labels.get(doc_name, [doc_name])
            if not any(lbl in response for lbl in labels):
                warnings.append(
                    f"Article {article} cité sans mentionner {labels[0]}"
                )

    return warnings


def build_rag_chain(vectorstore: Chroma, k: int = 4):
    """Construit le pipeline RAG complet."""
    llm = OllamaLLM(model="llama3.2", temperature=0)
    prompt = PromptTemplate(
        template=PROMPT_TEMPLATE,
        input_variables=["context", "question"]
    )
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )

    chain = (
        {
            "context":  retriever | format_context,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain, retriever


def ask(question: str, model_key: str = "camembert",
        k: int = 4, verbose: bool = True) -> dict:
    """
    Pose une question au RAG et retourne la réponse avec citations.
    Modèle par défaut : CamemBERT (meilleur context recall sur corpus FR)
    """
    vectorstore = load_vectorstore(model_key)
    chain, retriever = build_rag_chain(vectorstore, k=k)

    # Récupérer les chunks
    docs = retriever.invoke(question)
    citations = get_citations(docs)

    # Générer la réponse
    response = chain.invoke(question)

    # Valider les citations
    warnings = validate_citations(response, citations)

    if verbose:
        print(f"\n{'='*60}")
        print(f"{question}")
        print(f"{'='*60}")
        print(f"\n Réponse :\n{response}")
        print(f"\n Sources :")
        for c in citations:
            print(f"   • {c['reference']} (page {c['page']})")
        if warnings:
            print(f"\n Avertissements citations :")
            for w in warnings:
                print(f"   {w}")

    return {
        "question": question,
        "response": response,
        "citations": citations,
        "warnings": warnings,
        "docs": docs,
    }


if __name__ == "__main__":
    questions = [
        "Quel est le délai de notification en cas de violation de données personnelles ?",
        "Quelles sont les obligations des fournisseurs de systèmes d'IA à haut risque ?",
        "Quelles sont les sanctions en cas de non-conformité au DSA ?",
    ]

    print("=== Test du pipeline RAG ===")
    print("Modèle de retrieval : CamemBERT Large")
    print("(sélectionné via évaluation DeepEval — context recall 0.93)\n")

    for question in questions:
        result = ask(question, model_key="camembert")
        print("\n" + "─" * 60)