import React, { useState } from "react";

const EXAMPLE_QUESTIONS = [
  "Quel est le délai de notification en cas de violation de données personnelles ?",
  "Quelles sont les obligations des fournisseurs de systèmes d'IA à haut risque ?",
  "Quelles sont les sanctions en cas de non-conformité au DSA ?",
  "Qu'est-ce qu'un contrôleur d'accès selon le DMA ?",
  "Quelles entités sont soumises aux obligations du NIS2 ?",
];

const QuestionForm = ({ onSubmit, loading }) => {
  const [question, setQuestion] = useState("");
  const [modelKey, setModelKey] = useState("camembert");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!question.trim()) return;
    onSubmit({ question, model_key: modelKey, k: 4 });
  };

  const handleExample = (q) => {
    setQuestion(q);
  };

  return (
    <div style={styles.container}>
      <form onSubmit={handleSubmit}>
        <div style={styles.inputRow}>
          <textarea
            style={styles.textarea}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Posez votre question juridique..."
            rows={3}
          />
        </div>

        <div style={styles.controls}>
          <div style={styles.modelSelect}>
            <label style={styles.label}>Modèle d'embedding :</label>
            <select
              style={styles.select}
              value={modelKey}
              onChange={(e) => setModelKey(e.target.value)}
            >
              <option value="camembert">
                CamemBERT Large — Context Recall 0.93 
              </option>
              <option value="e5">
                E5-large — Context Recall 0.83
              </option>
            </select>
          </div>

          <button
            type="submit"
            style={loading ? styles.btnDisabled : styles.btn}
            disabled={loading || !question.trim()}
          >
            {loading ? "Recherche en cours..." : "🔍 Rechercher"}
          </button>
        </div>
      </form>

      {/* Questions exemples */}
      <div style={styles.examples}>
        <p style={styles.examplesTitle}>Questions exemples :</p>
        <div style={styles.examplesList}>
          {EXAMPLE_QUESTIONS.map((q, i) => (
            <button
              key={i}
              style={styles.exampleBtn}
              onClick={() => handleExample(q)}
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

const styles = {
  container: {
    background: "#1a1a2e",
    borderRadius: "12px",
    padding: "24px",
    marginBottom: "24px",
  },
  inputRow: { marginBottom: "16px" },
  textarea: {
    width: "100%",
    background: "#16213e",
    border: "1px solid #3730a3",
    borderRadius: "8px",
    padding: "12px",
    color: "#e2e8f0",
    fontSize: "14px",
    resize: "vertical",
    boxSizing: "border-box",
    fontFamily: "'Segoe UI', sans-serif",
  },
  controls: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: "16px",
    flexWrap: "wrap",
  },
  modelSelect: { display: "flex", alignItems: "center", gap: "10px" },
  label: { color: "#94a3b8", fontSize: "13px", whiteSpace: "nowrap" },
  select: {
    background: "#16213e",
    border: "1px solid #3730a3",
    borderRadius: "8px",
    padding: "8px 12px",
    color: "#e2e8f0",
    fontSize: "13px",
  },
  btn: {
    background: "#4f46e5",
    border: "none",
    borderRadius: "8px",
    padding: "10px 24px",
    color: "#ffffff",
    fontWeight: "bold",
    fontSize: "14px",
    cursor: "pointer",
    whiteSpace: "nowrap",
  },
  btnDisabled: {
    background: "#1e1b4b",
    border: "none",
    borderRadius: "8px",
    padding: "10px 24px",
    color: "#4338ca",
    fontWeight: "bold",
    fontSize: "14px",
    cursor: "not-allowed",
    whiteSpace: "nowrap",
  },
  examples: { marginTop: "16px" },
  examplesTitle: {
    color: "#64748b",
    fontSize: "12px",
    marginBottom: "8px",
  },
  examplesList: { display: "flex", flexDirection: "column", gap: "6px" },
  exampleBtn: {
    background: "transparent",
    border: "1px solid #1e293b",
    borderRadius: "6px",
    padding: "6px 10px",
    color: "#818cf8",
    fontSize: "12px",
    cursor: "pointer",
    textAlign: "left",
  },
};

export default QuestionForm;