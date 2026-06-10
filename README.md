# ⚖️ RAG Juridique Européen

Un chatbot intelligent capable de répondre à des questions en langage naturel sur les règlements européens majeurs (RGPD, AI Act, DSA, DMA, NIS2), avec citations automatiques des sources et évaluation rigoureuse de la qualité des réponses.

---

## 🎯 Présentation du projet

### À quoi ça sert ?

Ce projet permet à n'importe qui — juriste, entrepreneur, développeur ou citoyen — de poser des questions sur la réglementation européenne en langage courant et d'obtenir des réponses précises avec les références exactes des articles concernés.

**Exemples de questions :**
- *"Quel est le délai de notification en cas de violation de données personnelles ?"*
- *"Quelles sont les obligations des fournisseurs d'IA à haut risque ?"*
- *"Quelles sanctions encourt-on en cas de non-conformité au DSA ?"*

**Exemple de réponse :**
> Le délai de notification est de **72 heures** au plus tard après en avoir pris connaissance.
> *Source : RGPD — Article 33, page 52*

### Les données utilisées

Les documents analysés sont des **règlements officiels publiés par l'Union Européenne**, téléchargés directement depuis le site EUR-Lex (le journal officiel numérique de l'UE). Ce sont des textes publics, gratuits et officiels.

| Règlement | Nom complet | Sujet |
|---|---|---|
| **RGPD** | Règlement Général sur la Protection des Données | Protection des données personnelles des citoyens |
| **AI Act** | Règlement sur l'Intelligence Artificielle | Encadrement de l'IA selon le niveau de risque |
| **DSA** | Digital Services Act | Responsabilité des plateformes numériques |
| **DMA** | Digital Markets Act | Concurrence équitable dans le numérique |
| **NIS2** | Network and Information Security 2 | Cybersécurité des infrastructures critiques |

Ces 5 règlements représentent **plus de 7.6 MB de texte juridique**, soit environ **2 600 extraits** indexés et consultables.

### Interface utilisateur

L'application dispose d'une interface web moderne et intuitive :

- **Zone de saisie** — tapez votre question en français
- **Questions exemples** — cliquez pour tester directement
- **Sélecteur de modèle** — choisissez le modèle d'embedding (CamemBERT recommandé)
- **Réponse générée** — affichée avec le modèle utilisé
- **Sources citées** — chaque article cité est identifié avec son règlement et sa page

---

## 🚀 Lancement de l'application

### Prérequis

- Python 3.12+
- Node.js 18+
- [Ollama](https://ollama.com) installé et configuré

### Installation

```bash
# Cloner le projet
git clone <url-du-repo>
cd rag-eurlex-v2

# Créer et activer l'environnement virtuel
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Installer les dépendances Python
pip install -r requirements.txt

# Installer les dépendances React
cd app/frontend
npm install
cd ../..
```

### Télécharger le modèle LLM

```bash
ollama pull llama3.2
```

### Télécharger et indexer les documents

```bash
# Télécharger les 5 règlements EUR-Lex
python src/data_collection.py

# Indexer avec CamemBERT (modèle retenu)
python src/embeddings.py camembert

# Optionnel : indexer E5-large pour comparaison
python src/embeddings.py e5
```

### Lancer l'application

Ouvrir **3 terminaux** :

**Terminal 1 — LLM local**
```bash
ollama serve
```

**Terminal 2 — Backend API**
```bash
cd app/backend
uvicorn main:app --reload --port 8000
```

**Terminal 3 — Interface web**
```bash
cd app/frontend
npm start
```

Ouvrir le navigateur sur **http://localhost:3000**

---

## 🏗️ Architecture du projet

```
rag-eurlex-v2/
│
├── data/
│   ├── raw/                    # PDFs téléchargés depuis EUR-Lex
│   └── processed/              # Données intermédiaires
│
├── src/
│   ├── data_collection.py      # Téléchargement automatique des PDFs
│   ├── parsing.py              # Extraction structurée du texte + chunking
│   ├── chunking.py             # Wrapper de chunking
│   ├── embeddings.py           # Vectorisation + indexation ChromaDB
│   ├── retrieval.py            # Comparaison des modèles de retrieval
│   ├── generation.py           # Pipeline RAG complet + citations
│   └── evaluation.py          # Évaluation avec DeepEval
│
├── app/
│   ├── backend/
│   │   ├── main.py             # API FastAPI (endpoints /ask, /health, /corpus)
│   │   └── schemas.py          # Modèles de données Pydantic
│   └── frontend/
│       └── src/
│           ├── App.js
│           └── components/
│               ├── QuestionForm.jsx   # Formulaire de question
│               ├── ResponseCard.jsx   # Affichage de la réponse
│               └── CitationList.jsx   # Liste des sources citées
│
├── chroma_db_camembert/        # Base vectorielle CamemBERT
├── chroma_db_e5/               # Base vectorielle E5-large
├── evaluations/                # Résultats DeepEval JSON
├── requirements.txt
└── README.md
```

---

## ⚙️ Fonctionnement interne (pipeline RAG)

Le projet implémente un pipeline **RAG (Retrieval-Augmented Generation)** complet en 5 étapes :

### Étape 1 — Collecte des données

Les 5 règlements européens sont téléchargés automatiquement depuis EUR-Lex via leurs URLs officielles. Chaque document est sauvegardé au format PDF dans `data/raw/`.

```
AI Act  : 2.5 MB — 144 pages
DSA     : 1.7 MB — 102 pages
NIS2    : 1.3 MB — 73 pages
DMA     : 1.1 MB — 66 pages
RGPD    : 1.0 MB — 88 pages
Total   : 7.6 MB — 473 pages
```

### Étape 2 — Parsing structuré

L'extraction du texte utilise **pdfplumber** (meilleur que PyPDF sur les PDFs à mise en page complexe). Le parser identifie la structure hiérarchique de chaque règlement :

- **Articles** — obligations légales numérotés "Article X"
- **Considérants** — contexte et motivations numérotés "(1), (2)..."

Résultat : **1 323 chunks structurés** (405 articles + 918 considérants) sur les 5 règlements.

### Étape 3 — Chunking hybride

Les articles longs sont découpés en sous-chunks de maximum 800 caractères avec un overlap de 80 caractères pour préserver le contexte. Chaque sous-chunk reçoit un **préfixe de contexte** :

```
[RGPD — Article 33 — Notification à l'autorité de contrôle — partie 2/5]
...texte du sous-chunk...
```

Ce préfixe garantit que chaque chunk reste compréhensible hors de son contexte original.

Résultat : **2 633 chunks** prêts pour l'indexation.

### Étape 4 — Embeddings et indexation

Deux modèles d'embedding sont comparés :

| Modèle | Taille | Spécialité |
|---|---|---|
| `dangvantuan/sentence-camembert-large` | 1.35 GB | Français, similarité sémantique |
| `intfloat/multilingual-e5-large` | 2.24 GB | Multilingue, SOTA |

Chaque modèle indexe les 2 633 chunks dans une base **ChromaDB** séparée. Les vecteurs permettent une recherche sémantique : une question en langage naturel retrouve les passages les plus pertinents même sans correspondance exacte de mots.

### Étape 5 — Génération avec citations

Le pipeline de génération fonctionne ainsi :

```
Question utilisateur
       ↓
Embedding de la question
       ↓
Recherche dans ChromaDB (top-4 chunks)
       ↓
Formatage du contexte avec sources
       ↓
Génération par Ollama (Llama 3.2)
       ↓
Validation des citations
       ↓
Réponse + sources citées
```

Le prompt impose des règles strictes au LLM :
- Reformuler les balises source en langage naturel (`[RGPD — Article 33...]` → "Article 33 du RGPD")
- Ne jamais attribuer un article au mauvais règlement
- Ne jamais inventer d'informations absentes du contexte

---

## 📊 Évaluation et sélection du modèle

### Méthodologie

Le choix du modèle d'embedding est basé sur une évaluation rigoureuse avec **DeepEval**, un framework d'évaluation LLM open-source. Deux métriques ont été mesurées sur 5 questions de référence :

| Métrique | Description |
|---|---|
| **Answer Relevancy** | La réponse répond-elle bien à la question posée ? |
| **Contextual Recall** | Les chunks récupérés couvrent-ils la réponse de référence ? |

### Résultats

| Métrique | CamemBERT Large | E5-large |
|---|---|---|
| **Answer Relevancy** | 0.552 | 0.557 |
| **Contextual Recall** | **0.934** | 0.833 |

### Décision

**CamemBERT Large** a été retenu comme modèle de retrieval par défaut. Son avantage sur le **Contextual Recall** (+10.1 points) indique qu'il retrouve mieux les passages pertinents sur ce corpus en français — ce qui est cohérent : les textes juridiques européens étant traduits en français, un modèle spécialisé sur le français comprend mieux le vocabulaire juridique.

---

## 🔌 API Backend

L'API FastAPI expose 3 endpoints :

### `POST /ask`

Pose une question et obtient une réponse avec citations.

```json
// Requête
{
  "question": "Quel est le délai de notification RGPD ?",
  "model_key": "camembert",
  "k": 4
}

// Réponse
{
  "question": "Quel est le délai de notification RGPD ?",
  "response": "Le délai est de 72 heures...",
  "citations": [
    {
      "reference": "RGPD — Article 33 : Notification...",
      "doc_name": "RGPD",
      "type": "article",
      "article": 33,
      "page": 52
    }
  ],
  "warnings": [],
  "model_key": "camembert"
}
```

### `GET /health`

Statut de l'API et métriques d'évaluation.

### `GET /corpus`

Informations sur les documents indexés.

---

## 🛠️ Stack technique

| Composant | Technologie | Rôle |
|---|---|---|
| **LLM** | Ollama + Llama 3.2 | Génération des réponses (local, gratuit) |
| **Embeddings** | CamemBERT Large (HuggingFace) | Vectorisation des textes |
| **Vector DB** | ChromaDB | Stockage et recherche sémantique |
| **Framework RAG** | LangChain | Orchestration du pipeline |
| **Parsing PDF** | pdfplumber | Extraction structurée du texte |
| **Évaluation** | DeepEval | Métriques Answer Relevancy + Contextual Recall |
| **Backend** | FastAPI + Uvicorn | API REST |
| **Frontend** | React 18 + Axios | Interface utilisateur |

---

## 💡 Choix techniques justifiés

**Pourquoi Ollama et non une API payante ?**
Ollama permet d'exécuter Llama 3.2 en local — aucun coût, aucune limite de tokens, aucune donnée envoyée à un serveur externe. Idéal pour des documents juridiques potentiellement sensibles.

**Pourquoi pdfplumber et non PyPDF ?**
Les PDFs EUR-Lex ont une mise en page complexe avec colonnes et en-têtes. PyPDF produisait des espaces parasites (`ar ticle` au lieu de `article`). pdfplumber gère correctement cette mise en page.

**Pourquoi le chunking hybride par article ?**
Un chunking fixe (500 tokens) coupe les articles en milieu de phrase, perdant le contexte juridique. Le chunking par article préserve la cohérence sémantique de chaque obligation légale.

**Pourquoi CamemBERT plutôt que E5-large ?**
La décision est data-driven : l'évaluation DeepEval montre un Contextual Recall supérieur de +10.1 points pour CamemBERT sur ce corpus en français.

---

## 📈 Améliorations futures (v3.0)

- [ ] Hybrid search : BM25 + dense search + reranking cross-encoder
- [ ] Fine-tuning de l'embedding sur le vocabulaire juridique
- [ ] Ajout de nouveaux règlements (DORA, ePrivacy, Data Act)
- [ ] Interface multilingue (EN, DE, ES)
- [ ] Déploiement cloud (Railway ou Render)
- [ ] Mode comparaison : afficher les différences entre règlements

---

## 👤 Auteur

Projet réalisé dans le cadre d'un curriculum Data Science — M2 Mathématiques des données, Université Sorbonne Paris-Nord.

**Données** : [EUR-Lex — Journal officiel de l'Union Européenne](https://eur-lex.europa.eu)  
**Modèles** : [HuggingFace](https://huggingface.co) — dangvantuan/sentence-camembert-large, intfloat/multilingual-e5-large  
**LLM** : [Ollama](https://ollama.com) — Llama 3.2
