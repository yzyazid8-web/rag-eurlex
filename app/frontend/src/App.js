import React, { useState } from "react";
import axios from "axios";
import QuestionForm from "./components/QuestionForm";
import ResponseCard from "./components/ResponseCard";
import CitationList from "./components/CitationList";

const API_URL = "http://localhost:8000";

function App() {
  const [result, setResult]  = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]   = useState(null);

  const handleSubmit = async (payload) => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await axios.post(`${API_URL}/ask`, payload);
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Erreur de connexion à l'API");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.app}>
      {/* Header */}
      <div style={styles.header}>
        <h1 style={styles.title}> RAG Juridique Européen</h1>
        <p style={styles.subtitle}>
          Posez vos questions sur les règlements européens
        </p>
        <div style={styles.badges}>
          {["RGPD", "AI Act", "DSA", "DMA", "NIS2"].map(b => (
            <span key={b} style={styles.badge}>{b}</span>
          ))}
        </div>
      </div>

      {/* Contenu */}
      <div style={styles.content}>
        <QuestionForm onSubmit={handleSubmit} loading={loading} />

        {error && (
          <div style={styles.error}>{error}</div>
        )}

        {result && (
          <>
            <ResponseCard
              response={result.response}
              modelKey={result.model_key}
              warnings={result.warnings}
            />
            <CitationList citations={result.citations} />
          </>
        )}

        {!result && !loading && !error && (
          <div style={styles.placeholder}>
            <p style={styles.placeholderText}>
              Posez une question sur le RGPD, l'AI Act, le DSA, le DMA ou le NIS2.
            </p>
            <div style={styles.examples}>
              <p style={styles.examplesTitle}>Exemples :</p>
              {[
                "Quel est le délai de notification en cas de violation de données ?",
                "Quelles sont les obligations des fournisseurs d'IA à haut risque ?",
                "Quelles sont les sanctions en cas de non-conformité au DSA ?",
              ].map((q, i) => (
                <p key={i} style={styles.example}>→ {q}</p>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

const styles = {
  app: {
    minHeight: "100vh",
    background: "#0f0e17",
    fontFamily: "'Segoe UI', sans-serif",
  },
  header: {
    background: "#1a1a2e",
    borderBottom: "1px solid #16213e",
    padding: "28px 32px",
    marginBottom: "32px",
  },
  title: {
    color: "#e2e8f0",
    fontSize: "26px",
    margin: "0 0 6px",
  },
  subtitle: {
    color: "#94a3b8",
    fontSize: "14px",
    margin: "0 0 14px",
  },
  badges: { display: "flex", gap: "8px", flexWrap: "wrap" },
  badge: {
    background: "#16213e",
    color: "#818cf8",
    padding: "3px 10px",
    borderRadius: "20px",
    fontSize: "12px",
    border: "1px solid #3730a3",
  },
  content: {
    maxWidth: "850px",
    margin: "0 auto",
    padding: "0 24px 48px",
  },
  error: {
    background: "#450a0a",
    border: "1px solid #ef4444",
    borderRadius: "8px",
    padding: "12px 16px",
    color: "#fca5a5",
    marginBottom: "16px",
    fontSize: "14px",
  },
  placeholder: {
    background: "#1a1a2e",
    borderRadius: "12px",
    padding: "40px 32px",
    textAlign: "center",
  },
  placeholderText: {
    color: "#64748b",
    fontSize: "15px",
    marginBottom: "20px",
  },
  examples: { textAlign: "left", maxWidth: "500px", margin: "0 auto" },
  examplesTitle: {
    color: "#94a3b8",
    fontSize: "13px",
    marginBottom: "8px",
    fontWeight: "600",
  },
  example: {
    color: "#818cf8",
    fontSize: "13px",
    marginBottom: "6px",
    cursor: "pointer",
  },
};

export default App;