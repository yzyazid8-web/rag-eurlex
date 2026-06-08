import sys
import json
from pathlib import Path
from langchain_ollama import OllamaLLM
from deepeval.models.base_model import DeepEvalBaseLLM
from deepeval.metrics import (
    AnswerRelevancyMetric,
    ContextualRecallMetric,
    HallucinationMetric,
)
from deepeval.test_case import LLMTestCase

sys.path.insert(0, str(Path(__file__).parent))
from generation import load_vectorstore, build_rag_chain

RESULTS_PATH = Path("evaluations")

# ── Modèle Ollama pour DeepEval ───────────────────────────────
class OllamaEvaluator(DeepEvalBaseLLM):
    def __init__(self):
        self.model = OllamaLLM(model="llama3.2", temperature=0)

    def load_model(self):
        return self.model

    def generate(self, prompt: str) -> str:
        return self.model.invoke(prompt)

    async def a_generate(self, prompt: str) -> str:
        return self.generate(prompt)

    def get_model_name(self) -> str:
        return "llama3.2"


# ── Dataset d'évaluation ──────────────────────────────────────
EVAL_DATASET = [
    {
        "question":    "Quel est le délai de notification en cas de violation de données personnelles ?",
        "ground_truth": "Le responsable du traitement doit notifier la violation à l'autorité de contrôle dans les 72 heures après en avoir pris connaissance, conformément à l'Article 33 du RGPD."
    },
    {
        "question":    "Quelles sont les obligations des fournisseurs de systèmes d'IA à haut risque ?",
        "ground_truth": "Selon l'Article 16 de l'AI Act, les fournisseurs doivent veiller à la conformité du système, indiquer leurs coordonnées, mettre en place un système de gestion de la qualité et conserver la documentation technique."
    },
    {
        "question":    "Quelles sont les sanctions en cas de non-conformité au DSA ?",
        "ground_truth": "Selon l'Article 74 du DSA, les amendes peuvent atteindre 6% du chiffre d'affaires mondial annuel pour les violations graves, et 1% pour la fourniture d'informations inexactes."
    },
    {
        "question":    "Qu'est-ce qu'un contrôleur d'accès selon le DMA ?",
        "ground_truth": "Selon l'Article 3 du DMA, une entreprise est désignée contrôleur d'accès si elle a un poids important sur le marché intérieur, fournit un service de plateforme essentiel et bénéficie d'une position solide et durable."
    },
    {
        "question":    "Quelles entités sont soumises aux obligations du NIS2 ?",
        "ground_truth": "Selon le NIS2, les entités essentielles et importantes opérant dans des secteurs critiques comme l'énergie, les transports, la santé et les infrastructures numériques sont soumises aux obligations de cybersécurité."
    },
]


def evaluate_model(model_key: str, evaluator: OllamaEvaluator) -> dict:
    """Évalue le pipeline RAG pour un modèle d'embedding."""
    print(f"\n=== Évaluation — {model_key} ===")

    vectorstore      = load_vectorstore(model_key)
    chain, retriever = build_rag_chain(vectorstore, k=4)

    # 3 métriques fiables avec Ollama
    metrics = {
        "answer_relevancy":  AnswerRelevancyMetric(model=evaluator, threshold=0.5),
        "contextual_recall": ContextualRecallMetric(model=evaluator, threshold=0.5),
        "hallucination":     HallucinationMetric(model=evaluator, threshold=0.5),
    }

    scores = {k: [] for k in metrics}

    for item in EVAL_DATASET:
        question     = item["question"]
        ground_truth = item["ground_truth"]
        print(f"\n  ❓ {question[:55]}...")

        # Retrieval + génération
        docs     = retriever.invoke(question)
        contexts = [doc.page_content for doc in docs]
        response = chain.invoke(question)

        # Créer le test case DeepEval
        test_case = LLMTestCase(
            input=question,
            actual_output=response,
            expected_output=ground_truth,
            retrieval_context=contexts,
            context=contexts,
        )

        # Calculer chaque métrique
        for metric_name, metric in metrics.items():
            try:
                metric.measure(test_case)
                score = metric.score
                scores[metric_name].append(score)
                print(f"     {metric_name:<25} : {score:.4f}")
            except Exception as e:
                print(f"     {metric_name:<25} : erreur — {e}")
                scores[metric_name].append(0.0)

    # Moyennes
    avg_scores = {
        "model": model_key,
        **{k: round(sum(v) / len(v), 4) for k, v in scores.items() if v}
    }

    return avg_scores


if __name__ == "__main__":
    RESULTS_PATH.mkdir(exist_ok=True)

    print("=== Évaluation RAG — CamemBERT vs E5-large ===")
    print("Framework : DeepEval + Ollama Llama 3.2\n")
    print("Métriques :")
    print("  Answer Relevancy  → réponse pertinente à la question ?")
    print("  Contextual Recall → ground truth couverte par les chunks ?")
    print("  Hallucination     → réponse contient des hallucinations ?")
    print("  (score bas = moins d'hallucinations = mieux)\n")

    evaluator  = OllamaEvaluator()
    all_scores = []

    for model_key in ["camembert", "e5"]:
        scores = evaluate_model(model_key, evaluator)
        all_scores.append(scores)

    # Tableau comparatif
    metrics_list = ["answer_relevancy", "contextual_recall", "hallucination"]

    print(f"\n{'='*65}")
    print(f"{'Métrique':<25} {'CamemBERT':>15} {'E5-large':>15} {'Gagnant':>8}")
    print(f"{'-'*65}")

    for metric in metrics_list:
        cam = all_scores[0].get(metric, 0)
        e5  = all_scores[1].get(metric, 0)
        # Hallucination : score bas = moins d'hallucinations = mieux
        if metric == "hallucination":
            winner = "✅ E5" if e5 < cam else "⭐ CAM"
        else:
            winner = "✅ E5" if e5 > cam else "⭐ CAM"
        print(f"{metric:<25} {cam:>15.4f} {e5:>15.4f} {winner:>8}")

    # Score global (hors hallucination)
    cam_global = round(
        (all_scores[0].get("answer_relevancy", 0) +
         all_scores[0].get("contextual_recall", 0)) / 2, 4
    )
    e5_global = round(
        (all_scores[1].get("answer_relevancy", 0) +
         all_scores[1].get("contextual_recall", 0)) / 2, 4
    )
    winner_global = "✅ E5" if e5_global > cam_global else "⭐ CAM"
    print(f"{'-'*65}")
    print(f"{'Score global':<25} {cam_global:>15.4f} {e5_global:>15.4f} {winner_global:>8}")

    # Sauvegarder
    output = RESULTS_PATH / "evaluation_results.json"
    with open(output, "w", encoding="utf-8") as f:
        json.dump(all_scores, f, indent=2, ensure_ascii=False)
    print(f"\n💾 Résultats sauvegardés : {output}")