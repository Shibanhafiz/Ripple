"use client";
import { useEffect, useState } from "react";
import { getToken, clearToken, endpoints } from "@/lib/api";

export function useAuth() {
  const [token, setTokenState] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  useEffect(() => { setTokenState(getToken()); setLoading(false); }, []);
  const login = async (email: string, password: string) => {
    setError("");
    try {
      const res = await endpoints.login(email, password);
      window.localStorage.setItem("ripple_token", res.access_token);
      setTokenState(res.access_token);
      return true;
    } catch (e: any) { setError(e.message || "Login failed"); return false; }
  };
  const logout = () => { clearToken(); setTokenState(null); };
  return { token, loading, error, login, logout, isAuthenticated: !!token };
}
