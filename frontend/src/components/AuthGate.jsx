import { useState } from "react";
import { supabase } from "../lib/supabase";

export default function AuthGate() {
  const [isSignUp, setIsSignUp] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setMessage("");
    setLoading(true);
    try {
      const result = isSignUp
        ? await supabase.auth.signUp({ email, password })
        : await supabase.auth.signInWithPassword({ email, password });
      if (result.error) {
        setMessage(result.error.message);
      } else if (isSignUp && !result.data.session) {
        setMessage("Check your email to confirm your account, then sign in.");
      }
    } catch (error) {
      setMessage(error.message || "Authentication failed. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell auth-page">
      <form className="auth-card" onSubmit={submit}>
        <h1>PITCHKILL</h1>
        <p>Sign in to keep your pitch history private to your account.</p>
        <label htmlFor="auth-email">Email</label>
        <input id="auth-email" type="email" required autoComplete="email" value={email}
          onChange={(event) => setEmail(event.target.value)} />
        <label htmlFor="auth-password">Password</label>
        <input id="auth-password" type="password" required minLength={8}
          autoComplete={isSignUp ? "new-password" : "current-password"} value={password}
          onChange={(event) => setPassword(event.target.value)} />
        {message && <p role="status">{message}</p>}
        <button disabled={loading}>{loading ? "Please wait..." : isSignUp ? "Create account" : "Sign in"}</button>
        <button type="button" onClick={() => { setIsSignUp(!isSignUp); setMessage(""); }}>
          {isSignUp ? "Already have an account? Sign in" : "New here? Create an account"}
        </button>
      </form>
    </main>
  );
}
