import React from "react";

const RISK_COLORS = {
  RGPD: "#818cf8",
  AI_ACT: "#34d399",
  DSA: "#f59e0b",
  DMA: "#60a5fa",
  NIS2: "#f87171",
};

const ResponseCard = ({ response, modelKey, warnings }) => {
  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h3 style={styles.title}>Réponse</h3>
        <span style={styles.modelBadge}>
          {modelKey === "camembert" ? "CamemBERT Large" : "E5-large"}
        </span>
      </div>

      <div style={styles.response}>
        {response.split("\n").map((line, i) =>
          line.trim() ? (
            <p key={i} style={styles.paragraph}>{line}</p>
          ) : (
            <br key={i} />
          )
        )}
      </div>

      {warnings && warnings.length > 0 && (
        <div style={styles.warnings}>
          {warnings.map((w, i) => (
            <p key={i} style={styles.warning}>{w}</p>
          ))}
        </div>
      )}
    </div>
  );
};

const styles = {
  container: {
    background: "#1a1a2e",
    borderRadius: "12px",
    padding: "24px",
    marginBottom: "16px",
    borderLeft: "4px solid #4f46e5",
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: "16px",
  },
  title: {
    color: "#e2e8f0",
    fontSize: "16px",
    margin: 0,
  },
  modelBadge: {
    background: "#1e1b4b",
    color: "#818cf8",
    padding: "3px 10px",
    borderRadius: "20px",
    fontSize: "11px",
    border: "1px solid #3730a3",
  },
  response: {
    color: "#cbd5e1",
    fontSize: "14px",
    lineHeight: "1.7",
  },
  paragraph: {
    margin: "0 0 8px",
  },
  warnings: {
    marginTop: "16px",
    padding: "10px 14px",
    background: "#451a03",
    borderRadius: "8px",
    border: "1px solid #92400e",
  },
  warning: {
    color: "#fbbf24",
    fontSize: "12px",
    margin: "2px 0",
  },
};

export default ResponseCard;