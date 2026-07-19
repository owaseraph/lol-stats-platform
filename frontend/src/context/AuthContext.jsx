import { createContext, useContext, useEffect, useState } from 'react';
import * as authApi from '../api/auth';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    async function restoreSession() {
      if (!authApi.isLoggedIn()) {
        setIsLoading(false);
        return;
      }

      try {
        const profile = await authApi.getMe();
        setUser(profile);
      } catch {
        authApi.logout();
        setUser(null);
      } finally {
        setIsLoading(false);
      }
    }

    restoreSession();
  }, []);

  async function login(username, password) {
    await authApi.login({ username, password });
    const profile = await authApi.getMe();
    setUser(profile);
    return profile;
  }

  async function register(fields) {
    return authApi.register(fields);
  }

  function logout() {
    authApi.logout();
    setUser(null);
  }

  /**
   * Re-fetches the current user's profile and updates the shared state.
   * Used after an edit (e.g. ProfilePage saving a new display_name) so
   * the nav bar and anywhere else `user` is read stays in sync without
   * needing a full page reload.
   */
  async function refreshUser() {
    const profile = await authApi.getMe();
    setUser(profile);
    return profile;
  }

  const value = {
    user,
    isLoading,
    isAuthenticated: Boolean(user),
    login,
    register,
    logout,
    refreshUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === null) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}