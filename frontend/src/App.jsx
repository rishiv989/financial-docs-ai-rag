import React, { useState, useEffect } from 'react';
import AuthScreen from './components/AuthScreen';
import Dashboard from './components/Dashboard';

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isChecking, setIsChecking] = useState(true);

  useEffect(() => {
    // Check execution on reload lifecycle
    const token = localStorage.getItem('token');
    if (token) setIsAuthenticated(true);
    setIsChecking(false);
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsAuthenticated(false);
  };

  if (isChecking) return null;

  return isAuthenticated ? (
    <Dashboard onLogout={handleLogout} />
  ) : (
    <AuthScreen onLoginSuccess={() => setIsAuthenticated(true)} />
  );
}
