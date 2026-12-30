import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export default function Header() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();

  function logout() {
    navigate("/");
    signOut();
  }

  return (
    <header className="header">
      <div className="container header-row">
        <Link to="/" className="brand">
          <img src="/logo.png" alt="" width="32" height="32" />
          Fizota
        </Link>
        <nav>
          {user ? (
            <>
              <span className="hello">Hi, {user.name}</span>
              <Link to="/add-package" className="button">Add package</Link>
              <button className="link-button" onClick={logout}>Log out</button>
            </>
          ) : (
            <>
              <Link to="/register">Sign up</Link>
              <Link to="/login" className="button">Log in</Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
