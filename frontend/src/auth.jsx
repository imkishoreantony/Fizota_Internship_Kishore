import { createContext, useContext, useEffect, useState } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { loadSession, saveSession } from "./api";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [session, setSession] = useState(loadSession);

  function update(next) {
    saveSession(next);
    setSession(next);
  }

  useEffect(() => {
    const expire = () => update(null);
    window.addEventListener("session-expired", expire);
    return () => window.removeEventListener("session-expired", expire);
  }, []);

  const value = {
    user: session?.user ?? null,
    signIn: ({ token, user }) => update({ token, user }),
    signOut: () => update(null),
  };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// Sends visitors to the login page, then back to where they were going.
export function RequireLogin({ children }) {
  const { user } = useAuth();
  const { pathname } = useLocation();
  return user ? children : <Navigate to="/login" replace state={{ from: pathname }} />;
}
