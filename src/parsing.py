import re
import pdfplumber
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional

RAW_PATH = Path("data/raw")
PROCESSED_PATH = Path("data/processed")


@dataclass
class Chunk:
    """Unité de texte structurée extraite d'un règlement."""
    doc_name: str
    chunk_type: str        # "article" | "considerant"
    article_num: Optional[int]
    article_title: Optional[str]
    text: str
    page_start: int
    source: str


def extract_text_from_pdf(pdf_path: Path) -> List[dict]:
    """Extrait le texte page par page avec pdfplumber."""
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text and len(text.strip()) > 30:
                pages.append({
                    "page": i + 1,
                    "text": text.strip()
                })
    return pages


def clean_text(text: str) -> str:
    """Nettoie le texte extrait."""
    text = re.sub(r'L \d+/\d+\s+FR\s+Journal officiel[^\n]*', '', text)
    text = re.sub(r'\d+\.\d+\.\d{4}\s+FR\s+Journal officiel[^\n]*', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def parse_document(pdf_path: Path) -> List[Chunk]:
    """Parse un règlement EUR-Lex avec extraction structurée."""
    doc_name = pdf_path.stem.upper()
    pages = extract_text_from_pdf(pdf_path)

    if not pages:
        return []

    chunks = []

    # Reconstruire texte ligne par ligne avec mapping page
    full_lines = []
    line_pages = []

    for p in pages:
        for line in p["text"].split("\n"):
            full_lines.append(line.strip())
            line_pages.append(p["page"])

    # Extraire les articles 
    article_pattern = re.compile(
        r'^Article\s+(\d+|premier|I{1,3}V?|V?I{0,3})$',
        re.IGNORECASE
    )

    article_positions = []
    for i, line in enumerate(full_lines):
        if article_pattern.match(line):
            # Récupérer le titre - ligne suivante non vide
            title = ""
            for j in range(i + 1, min(i + 4, len(full_lines))):
                if full_lines[j].strip():
                    title = full_lines[j].strip()
                    break
            article_positions.append((i, line, title, line_pages[i]))

    # Extraire le texte de chaque article
    for idx, (pos, art_line, title, page) in enumerate(article_positions):
        raw_num = article_pattern.match(art_line).group(1)
        if raw_num.lower() == "premier":
            art_num = 1
        else:
            try:
                art_num = int(raw_num)
            except ValueError:
                art_num = idx + 1

        end_pos = article_positions[idx + 1][0] if idx + 1 < len(article_positions) else len(full_lines)
        art_text = clean_text(" ".join(full_lines[pos:end_pos]))

        if len(art_text) > 50:
            chunks.append(Chunk(
                doc_name = doc_name,
                chunk_type = "article",
                article_num = art_num,
                article_title = title,
                text = art_text[:2000],
                page_start = page,
                source = str(pdf_path)
            ))

    # Extraire les considérants 
    considerant_pattern = re.compile(r'^\((\d+)\)\s+(.+)', re.IGNORECASE)

    i = 0
    while i < len(full_lines):
        line  = full_lines[i]
        match = considerant_pattern.match(line)

        if match:
            cons_num = int(match.group(1))

            # Ignorer les références bibliographiques (JO C, JO L...)
            if re.search(r'JO [CL] \d+|^\(\d+\)\s+JO', line):
                i += 1
                continue

            # Collecter les lignes jusqu'au prochain (N) ou Article
            cons_lines = [line]
            j = i + 1
            while j < len(full_lines):
                next_line = full_lines[j]
                if (considerant_pattern.match(next_line) or
                        re.match(r'^Article\s+\d+', next_line, re.IGNORECASE)):
                    break
                cons_lines.append(next_line)
                j += 1

            cons_text = clean_text(" ".join(cons_lines))

            if len(cons_text) > 80:
                chunks.append(Chunk(
                    doc_name = doc_name,
                    chunk_type = "considerant",
                    article_num  = cons_num,
                    article_title = f"Considérant {cons_num}",
                    text = cons_text[:1500],
                    page_start = line_pages[i],
                    source = str(pdf_path)
                ))
            i = j
        else:
            i += 1

    return chunks


if __name__ == "__main__":
    PROCESSED_PATH.mkdir(parents=True, exist_ok=True)

    all_chunks = []
    print("Parsing des règlements EUR-Lex\n")

    for pdf_file in sorted(RAW_PATH.glob("*.pdf")):
        chunks = parse_document(pdf_file)
        all_chunks.extend(chunks)

        articles = sum(1 for c in chunks if c.chunk_type == "article")
        considerants = sum(1 for c in chunks if c.chunk_type == "considerant")
        print(f"{pdf_file.stem.upper():10} — {articles:3} articles | {considerants:3} considérants")

    print(f"\nTotal : {len(all_chunks)} chunks structurés")

    # Aperçu articles
    print("\nExemples d'articles")
    articles = [c for c in all_chunks if c.chunk_type == "article"]
    for a in articles[:3]:
        print(f"\n[{a.doc_name}] Article {a.article_num} - {a.article_title}")
        print(f"  {a.text[:200]}...")

    # Aperçu considérants
    print("\nExemples de considérants")
    considerants = [c for c in all_chunks if c.chunk_type == "considerant"]
    for c in considerants[:3]:
        print(f"\n[{c.doc_name}] {c.article_title}")
        print(f"  {c.text[:200]}...")