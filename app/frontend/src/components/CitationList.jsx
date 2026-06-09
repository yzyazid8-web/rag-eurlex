import React from "react";

const DOC_COLORS = {
  RGPD:   { bg: "#1e1b4b", border: "#4f46e5", text: "#818cf8" },
  AI_ACT: { bg: "#064e3b", border: "#10b981", text: "#34d399" },
  DSA:    { bg: "#451a03", border: "#f59e0b", text: "#fbbf24" },
  DMA:    { bg: "#0c1a2e", border: "#3b82f6", text: "#60a5fa" },
  NIS2:   { bg: "#450a0a", border: "#ef4444", text: "#f87171" },
};

const CitationList = ({ citations }) => {
  if (!citations || citations.length === 0) return null;

  return (
    <div style={styles.container}>
      <h3 style={styles.title}> Sources utilisées</h3>
      <div style={styles.list}>
        {citations.map((c, i) => {
          const colors = DOC_COLORS[c.doc_name] || DOC_COLORS["RGPD"];
          return (
            <div key={i} style={{
              ...styles.citation,
              background: colors.bg,
              borderLeft: `3px solid ${colors.border}`,
            }}>
              <div style={styles.citationHeader}>
                <span style={{
                  ...styles.docBadge,
                  color: colors.text,
                  border: `1px solid ${colors.border}`,
                }}>
                  {c.doc_name.replace("_", " ")}
                </span>
                {c.type === "article" && (
                  <span style={styles.articleNum}>
                    Article {c.article}
                  </span>
                )}
                <span style={styles.page}>page {c.page}</span>
              </div>
              <p style={styles.citationTitle}>{c.titre}</p>
            </div>
          );
        })}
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
  title: {
    color: "#e2e8f0",
    fontSize: "16px",
    margin: "0 0 16px",
  },
  list: {
    display: "flex",
    flexDirection: "column",
    gap: "10px",
  },
  citation: {
    borderRadius: "8px",
    padding: "12px 16px",
  },
  citationHeader: {
    display: "flex",
    alignItems: "center",
    gap: "10px",
    marginBottom: "6px",
  },
  docBadge: {
    background: "transparent",
    padding: "2px 8px",
    borderRadius: "12px",
    fontSize: "11px",
    fontWeight: "600",
  },
  articleNum: {
    color: "#94a3b8",
    fontSize: "12px",
    fontWeight: "600",
  },
  page: {
    color: "#475569",
    fontSize: "11px",
    marginLeft: "auto",
  },
  citationTitle: {
    color: "#94a3b8",
    fontSize: "13px",
    margin: 0,
    fontStyle: "italic",
  },
};

export default CitationList;