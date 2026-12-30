import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { register } from "../api";
import { useAuth } from "../auth";
import Field from "../components/Field";

export default function Register() {
  const { user } = useAuth();
  const { state } = useLocation();
  const navigate = useNavigate();
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/" replace />;

  async function submit(event) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError(null);
    try {
      await register(values);
      navigate("/login", { state: { from: state?.from, registered: values.email } });
    } catch (e) {
      setError(e);
      setBusy(false);
    }
  }

  const fields = error?.fields ?? {};
  return (
    <form className="panel" onSubmit={submit} noValidate>
      <h1>Sign up</h1>
      {error && <p className="form-error" role="alert">{error.message}</p>}
      <Field label="Name" name="name" autoComplete="name" error={fields.name} />
      <Field label="Email" name="email" type="email" autoComplete="email" error={fields.email} />
      <Field label="Password (at least 8 characters)" name="password" type="password" autoComplete="new-password" error={fields.password} />
      <button className="button wide" disabled={busy}>{busy ? "Creating account…" : "Sign up"}</button>
      <p className="muted">Already have an account? <Link to="/login">Log in</Link></p>
    </form>
  );
}
