"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, ApiError } from "@/lib/api-client";

interface User {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "manager" | "driver";
  company_id: string;
}

interface Company {
  id: string;
  name: string;
  slug: string;
}

interface AuthState {
  user: User | null;
  company: Company | null;
  accessToken: string | null;
  isLoading: boolean;
}

interface RegisterData {
  company_name: string;
  full_name: string;
  email: string;
  password: string;
}

interface AuthResponse {
  access_token: string;
  user: User;
  company: Company;
}

interface RefreshResponse {
  access_token: string;
}

interface AuthContextType extends AuthState {
  login: (email: string, password: string) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | null>(null);

const STORAGE_KEY = "fleetly_user";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<AuthState>({
    user: null,
    company: null,
    accessToken: null,
    isLoading: true,
  });

  const router = useRouter();

  const applyAuth = useCallback((data: AuthResponse) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ user: data.user, company: data.company }));
    setState({
      user: data.user,
      company: data.company,
      accessToken: data.access_token,
      isLoading: false,
    });
  }, []);

  // Restaurare sesiune la refresh de pagină
  useEffect(() => {
    api
      .post<RefreshResponse>("/api/v1/auth/refresh")
      .then((refreshData) => {
        const stored = localStorage.getItem(STORAGE_KEY);
        if (stored) {
          const { user, company } = JSON.parse(stored) as { user: User; company: Company };
          setState({ user, company, accessToken: refreshData.access_token, isLoading: false });
        } else {
          setState((s) => ({ ...s, isLoading: false }));
        }
      })
      .catch(() => {
        setState((s) => ({ ...s, isLoading: false }));
      });
  }, []);

  const login = useCallback(
    async (email: string, password: string) => {
      const data = await api.post<AuthResponse>("/api/v1/auth/login", { email, password });
      applyAuth(data);
      router.push("/dashboard");
    },
    [applyAuth, router]
  );

  const register = useCallback(
    async (formData: RegisterData) => {
      const data = await api.post<AuthResponse>("/api/v1/auth/register", formData);
      applyAuth(data);
      router.push("/dashboard");
    },
    [applyAuth, router]
  );

  const logout = useCallback(async () => {
    try {
      await api.post("/api/v1/auth/logout");
    } catch {
      // Continuăm logout-ul chiar dacă serverul returnează eroare
    }
    localStorage.removeItem(STORAGE_KEY);
    setState({ user: null, company: null, accessToken: null, isLoading: false });
    router.push("/login");
  }, [router]);

  return (
    <AuthContext.Provider value={{ ...state, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextType {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth trebuie folosit în interiorul AuthProvider");
  return ctx;
}
