import React, { createContext, useContext, useEffect, useState } from 'react';
import { api, setDemoUserIdHeader } from '../api/client';
import { DemoUser } from '../types';

interface RoleContextValue {
  users: DemoUser[];
  currentUser: DemoUser | null;
  setCurrentUserId: (id: string) => void;
  vertexConfigured: boolean;
  storageMode: string;
  resetDemo: () => Promise<void>;
}

const RoleContext = createContext<RoleContextValue>({
  users: [],
  currentUser: null,
  setCurrentUserId: () => {},
  vertexConfigured: false,
  storageMode: 'Session-Scoped Demo Mode',
  resetDemo: async () => {},
});

export const RoleProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [users, setUsers] = useState<DemoUser[]>([]);
  const [currentUserId, setUserId] = useState<string>('cust-01');
  const [vertexConfigured, setVertexConfigured] = useState<boolean>(false);
  const [storageMode, setStorageMode] = useState<string>('Session-Scoped Demo Mode');

  useEffect(() => {
    api.users().then((res) => setUsers(res.users)).catch(() => {});
    api.health().then((h) => {
      setVertexConfigured(h.vertex_ai_configured);
      setStorageMode(h.storage_mode);
    }).catch(() => {});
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
      value={{ users, currentUser, setCurrentUserId, vertexConfigured, storageMode, resetDemo }}
    >
      {children}
    </RoleContext.Provider>
  );
};

export const useRole = () => useContext(RoleContext);
