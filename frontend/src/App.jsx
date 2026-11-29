import { useEffect, useState } from "react";
import PitchInput from "./components/PitchInput";
import ResultPanel from "./components/ResultPanel";
import HistoryPanel from "./components/HistoryPanel";
import AuthGate from "./components/AuthGate";
import { supabase } from "./lib/supabase";
import { apiFetch } from "./lib/api";

const API = (import.meta.env.VITE_API_URL || "https://startup-pitch-validator.onrender.com").replace(/\/$/, "");

export default function App() {
  const [session, setSession] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [tab, setTab] = useState("pitch");

  useEffect(() => {
    let active = true;
    supabase.auth.getSession().then(({ data, error }) => {
      if (!active) return;
      if (error) console.error("Could not restore the auth session", error);
      setSession(data.session);
      setAuthLoading(false);
    });
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession);
      setAuthLoading(false);
    });
    return () => {
      active = false;
      subscription.unsubscribe();
    };
  }, []);

  async function handleSubmit(pitchText, persona) {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await apiFetch(`${API}/evaluate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pitch_text: pitchText, persona }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Evaluation failed");
      }
      const data = await res.json();
      setResult(data);
      setTab("result");
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  if (authLoading) return <div className="app-shell">Loading your secure session...</div>;
  if (!session) return <AuthGate />;

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="header-inner">
          <div className="logo-block">
            <span className="logo-mark">▲</span>
            <span className="logo-text">PITCHKILL</span>
            <span className="logo-sub">VC Evaluation Engine</span>
          </div>
          <nav className="tab-nav">
            <button className={`tab-btn ${tab === "pitch" ? "active" : ""}`} onClick={() => setTab("pitch")}>Submit Pitch</button>
            {result && <button className={`tab-btn ${tab === "result" ? "active" : ""}`} onClick={() => setTab("result")}>Results</button>}
            <button className={`tab-btn ${tab === "history" ? "active" : ""}`} onClick={() => setTab("history")}>History</button>
          </nav>
          <div className="auth-controls">
            <span>{session.user.email}</span>
            <button onClick={() => supabase.auth.signOut()}>Sign out</button>
          </div>
        </div>
      </header>

      <main className="main-content">
        {tab === "pitch" && (
          <PitchInput onSubmit={handleSubmit} loading={loading} error={error} />
        )}
        {tab === "result" && result && (
          <ResultPanel result={result} onBack={() => setTab("pitch")} />
        )}
        {tab === "history" && (
          <HistoryPanel api={API} />
        )}
      </main>
    </div>
  );
}
