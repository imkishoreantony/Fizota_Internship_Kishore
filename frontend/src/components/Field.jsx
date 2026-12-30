import { useId } from "react";

// A labelled input (or select, when it has children) with its error message.
export default function Field({ label, error, children, ...props }) {
  const id = useId();
  const Control = children ? "select" : "input";
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <Control
        id={id}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? `${id}-error` : undefined}
        {...props}
      >
        {children}
      </Control>
      {error && <p id={`${id}-error`} className="field-error">{error}</p>}
    </div>
  );
}
