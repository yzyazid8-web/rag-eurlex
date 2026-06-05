import requests
from pathlib import Path

RAW_PATH = Path("data/raw")

REGLEMENTS = {
    "RGPD": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32016R0679",
        "filename": "rgpd.pdf",
        "description": "Règlement Général sur la Protection des Données"
    },
    "DSA": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R2065",
        "filename": "dsa.pdf",
        "description": "Digital Services Act"
    },
    "DMA": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R1925",
        "filename": "dma.pdf",
        "description": "Digital Markets Act"
    },
    "NIS2": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022L2555",
        "filename": "nis2.pdf",
        "description": "Directive NIS2 — Cybersécurité"
    },
    "AI_ACT": {
        "url": "https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=OJ:L_202401689",
        "filename": "ai_act.pdf",
        "description": "Règlement sur l'Intelligence Artificielle"
    },
}


def download_pdf(name: str, url: str, filename: str) -> bool:
    """Télécharge un PDF depuis EUR-Lex."""
    filepath = RAW_PATH / filename
    if filepath.exists():
        print(f" {name} déjà téléchargé ({filepath.stat().st_size/1024/1024:.1f} MB)")
        return True

    print(f" Téléchargement {name}...")
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()

        if "application/pdf" not in response.headers.get("Content-Type", ""):
            print(f" {name} - réponse non PDF")
            return False

        filepath.write_bytes(response.content)
        size = filepath.stat().st_size / (1024 * 1024)
        print(f"{name} = {size:.1f} MB")
        return True

    except Exception as e:
        print(f"{name} - erreur : {e}")
        return False


if __name__ == "__main__":
    RAW_PATH.mkdir(parents=True, exist_ok=True)
    print("Téléchargement des règlements EUR-Lex\n")

    success = 0
    for name, info in REGLEMENTS.items():
        ok = download_pdf(name, info["url"], info["filename"])
        if ok:
            success += 1

    print(f"\n{'='*40}")
    print(f"{success}/{len(REGLEMENTS)} règlements téléchargés")
    print("\nFichiers disponibles :")
    for f in sorted(RAW_PATH.glob("*.pdf")):
        size = f.stat().st_size / (1024 * 1024)
        print(f"  {f.name:<15} {size:.1f} MB")