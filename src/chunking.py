import re
from pathlib import Path
from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

import sys
sys.path.insert(0, str(Path(__file__).parent))
from parsing import parse_document, Chunk, RAW_PATH


def chunk_article(chunk: Chunk, max_size: int = 800,
                  overlap: int = 80) -> List[Document]:
    """
    Découpe un article en sous-chunks si nécessaire.
    Chaque sous-chunk conserve les métadonnées de l'article parent.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=max_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", "! ", "? ", "; ", " ", ""]
    )

    text = chunk.text

    if len(text) <= max_size:
        # Article court - garder tel quel
        return [Document(
            page_content=text,
            metadata={
                "doc_name": chunk.doc_name,
                "chunk_type": chunk.chunk_type,
                "article_num": chunk.article_num,
                "article_title": chunk.article_title,
                "page_start": chunk.page_start,
                "source": chunk.source,
                "sub_chunk": 0,
                "n_sub_chunks": 1,
            }
        )]

    # Article long - découper en respectant les phrases
    sub_texts = splitter.split_text(text)
    docs = []

    for i, sub_text in enumerate(sub_texts):
        docs.append(Document(
            page_content=sub_text,
            metadata={
                "doc_name": chunk.doc_name,
                "chunk_type": chunk.chunk_type,
                "article_num": chunk.article_num,
                "article_title": chunk.article_title,
                "page_start": chunk.page_start,
                "source": chunk.source,
                "sub_chunk": i,
                "n_sub_chunks": len(sub_texts),
            }
        ))

    return docs


def build_corpus(max_size: int = 800) -> List[Document]:
    """
    Construit le corpus complet à partir de tous les PDFs.
    """
    all_docs = []

    for pdf_file in sorted(RAW_PATH.glob("*.pdf")):
        chunks = parse_document(pdf_file)
        doc_docs = []

        for chunk in chunks:
            sub_docs = chunk_article(chunk, max_size=max_size)
            doc_docs.extend(sub_docs)

        articles = sum(1 for c in chunks if c.chunk_type == "article")
        considerants = sum(1 for c in chunks if c.chunk_type == "considerant")
        print(f"{pdf_file.stem.upper():10} - "
              f"{articles} articles | {considerants} considérants → "
              f"{len(doc_docs)} chunks")

        all_docs.extend(doc_docs)

    return all_docs


if __name__ == "__main__":
    print("Construction du corpus\n")
    docs = build_corpus(max_size=800)

    print(f"\nTotal : {len(docs)} chunks")

    # Statistiques
    sizes = [len(d.page_content) for d in docs]
    print(f"Taille moyenne : {sum(sizes)//len(sizes)} chars")
    print(f"Taille min : {min(sizes)} chars")
    print(f"Taille max : {max(sizes)} chars")

    # Vérification qualité
    print("\nVérification qualité")
    print("Les 5 premiers chunks commencent par :")
    for d in docs[:5]:
        meta = d.metadata
        print(f"\n  [{meta['doc_name']}] Article {meta['article_num']} "
              f"- {meta['article_title']}")
        print(f"  {d.page_content[:150]}...")