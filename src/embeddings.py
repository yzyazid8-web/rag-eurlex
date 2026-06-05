# Dans un notebook ou directement en Python, cherchons le vrai format
import pdfplumber
from pathlib import Path

with pdfplumber.open(Path("data/raw/rgpd.pdf")) as pdf:
    # Chercher "Article" dans les 20 premières pages
    for i in range(min(20, len(pdf.pages))):
        text = pdf.pages[i].extract_text()
        if text and "Article" in text:
            # Afficher les lignes contenant Article
            for line in text.split("\n"):
                if "Article" in line:
                    print(f"Page {i+1}: '{line}'")