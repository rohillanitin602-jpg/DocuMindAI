import { createContext, useContext, useEffect, useState } from "react";
import { api, getToken, setToken } from "../services/api.js";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!getToken());

  useEffect(() => {
    if (!getToken()) return;
    api.me().then(setUser).catch(() => setToken(null)).finally(() => setLoading(false));
  }, []);

  const authenticate = async (fn, data) => {
    const res = await fn(data);
    setToken(res.access_token);
    setUser(res.user);
  };
  const login = (d) => authenticate(api.login, d);
  const register = (d) => authenticate(api.register, d);
  const logout = () => { setToken(null); setUser(null); };

  return <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>;
}
