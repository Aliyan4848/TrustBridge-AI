import React, { createContext, useContext, useEffect, useState } from 'react';
import { api, setDemoUserIdHeader } from '../api/client';
import { DemoUser } from '../types';

interface RoleContextValue {
  users: DemoUser[];
  currentUser: DemoUser | null;
  setCurrentUserId: (id: string) => void;
  geminiConfigured: boolean | null;
  healthUnavailable: boolean;
  storageMode: string;
  resetDemo: () => Promise<void>;
}

const RoleContext = createContext<RoleContextValue>({
  users: [],
  currentUser: null,
  setCurrentUserId: () => {},
  geminiConfigured: null,
  healthUnavailable: false,
  storageMode: 'Session-Scoped Demo Mode',
  resetDemo: async () => {},
});

export const RoleProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [users, setUsers] = useState<DemoUser[]>([]);
  const [currentUserId, setUserId] = useState<string>('cust-01');
  const [geminiConfigured, setGeminiConfigured] = useState<boolean | null>(null);
  const [healthUnavailable, setHealthUnavailable] = useState(false);
  const [storageMode, setStorageMode] = useState<string>('Session-Scoped Demo Mode');

  useEffect(() => {
    api.users().then((res) => setUsers(res.users)).catch(() => {});
    let active = true;
    const checkHealth = () => api.health().then((h) => {
      if (!active) return;
      setGeminiConfigured(h.gemini_api_configured);
      setStorageMode(h.storage_mode);
      setHealthUnavailable(false);
    }).catch(() => {
      if (!active) return;
      setGeminiConfigured(null);
      setHealthUnavailable(true);
    });
    checkHealth();
    const timer = window.setInterval(checkHealth, 30000);
    return () => { active = false; window.clearInterval(timer); };
  }, []);

  const setCurrentUserId = (id: string) => {
    setDemoUserIdHeader(id);
    setUserId(id);
  };

  const resetDemo = async () => {
    await api.resetDemo();
    window.location.reload();
  };

  const currentUser = users.find((u) => u.id === currentUserId) || users[0] || null;

  return (
    <RoleContext.Provider
      value={{ users, currentUser, setCurrentUserId, geminiConfigured, healthUnavailable, storageMode, resetDemo }}
    >
      {children}
    </RoleContext.Provider>
  );
};

export const useRole = () => useContext(RoleContext);
