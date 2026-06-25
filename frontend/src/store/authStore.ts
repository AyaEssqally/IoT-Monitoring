import { create } from "zustand";

interface AuthState {
  token: string | null;
  user: { email: string } | null;
  login: (token: string, email: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem("jwt"),
  user: localStorage.getItem("user_email")
    ? { email: localStorage.getItem("user_email")! }
    : null,
  login: (token, email) => {
    localStorage.setItem("jwt", token);
    localStorage.setItem("user_email", email);
    set({ token, user: { email } });
  },
  logout: () => {
    localStorage.removeItem("jwt");
    localStorage.removeItem("user_email");
    set({ token: null, user: null });
  },
}));
