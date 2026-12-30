import { useState } from "react";
import { Link, Navigate, useLocation } from "react-router-dom";
import { login } from "../api";
import { useAuth } from "../auth";
import Field from "../components/Field";

export default function Login() {
  const { user, signIn } = useAuth();
  const { state } = useLocation();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Also runs right after a successful login.
  if (user) return <Navigate to={state?.from ?? "/"} replace />;

  async function submit(event) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError("");
    try {
      signIn(await login(values));
    } catch (e) {
      setError(e.message);
      setBusy(false);
    }
  }

  return (
    <form className="panel" onSubmit={submit}>
      <h1>Log in</h1>
      {state?.registered && <p className="success">Account created. Log in to continue.</p>}
      {error && <p className="form-error" role="alert">{error}</p>}
      <Field label="Email" name="email" type="email" autoComplete="email" required defaultValue={state?.registered} />
      <Field label="Password" name="password" type="password" autoComplete="current-password" required />
      <button className="button wide" disabled={busy}>{busy ? "Logging in…" : "Log in"}</button>
      <p className="muted">New here? <Link to="/register" state={{ from: state?.from }}>Sign up</Link></p>
    </form>
  );
}
