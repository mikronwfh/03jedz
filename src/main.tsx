import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";

class ErrorBoundary extends React.Component<
  { children: React.ReactNode },
  { hasError: boolean; error?: Error }
> {
  constructor(props: any) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          minHeight: "100vh",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          background: "#1a1a2e",
          color: "#eee",
          fontFamily: "monospace",
          padding: "2rem"
        }}>
          <h1 style={{ color: "#ff6b6b", marginBottom: "1rem" }}>
            ⚠️ Błąd w aplikacji
          </h1>
          <pre style={{
            background: "#0f0f1e",
            padding: "1rem",
            borderRadius: "8px",
            maxWidth: "90%",
            overflow: "auto"
          }}>
            {this.state.error?.toString()}
          </pre>
          <p style={{ marginTop: "1rem", opacity: 0.7 }}>
            Sprawdź konsolę DevTools (F12) po więcej szczegółów
          </p>
        </div>
      );
    }
    return this.props.children;
  }
}

const root = document.getElementById("root");
if (!root) throw new Error("Element #root nie istnieje w DOM");

ReactDOM.createRoot(root).render(
  <React.StrictMode>
    <ErrorBoundary>
      <App />
    </ErrorBoundary>
  </React.StrictMode>
);
