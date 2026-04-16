import React, { useState } from 'react';
import { Lock, Mail, Vault } from 'lucide-react';
import api from '../api';

export default function AuthScreen({ onLoginSuccess }) {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (isLogin) {
        // FastAPI standard oauth2 demands Form payload
        const formData = new FormData();
        formData.append('username', email); 
        formData.append('password', password);

        const res = await api.post('/auth/login', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
        
        localStorage.setItem('token', res.data.access_token);
        onLoginSuccess();
      } else {
        await api.post('/auth/register', { email, password });
        setIsLogin(true);
        setError("Account clearance granted! Please log in.");
        document.querySelector('.error-text').style.color = "#10b981"; 
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Fatal network authentication logic breakdown.");
      document.querySelector('.error-text').style.color = "var(--danger)";
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card glass-panel">
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1.5rem', color: 'var(--accent-color)' }}>
          <Vault size={48} />
        </div>
        <h1 className="auth-title">{isLogin ? 'Data Clearance' : 'Create Clearance'}</h1>
        <p className="auth-subtitle">Encrypted Financial AI System</p>

        {error && <div className="error-text">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Analyst Email Protocol</label>
            <div style={{ position: 'relative' }}>
              <Mail size={18} style={{ position: 'absolute', left: '12px', top: '14px', color: 'var(--text-dim)' }} />
              <input 
                type="email" 
                placeholder="analyst@finance.com" 
                style={{ width: '100%', paddingLeft: '2.5rem' }}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label>Master Passphrase Node</label>
            <div style={{ position: 'relative' }}>
              <Lock size={18} style={{ position: 'absolute', left: '12px', top: '14px', color: 'var(--text-dim)' }} />
              <input 
                type="password" 
                placeholder="••••••••" 
                style={{ width: '100%', paddingLeft: '2.5rem' }}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
          </div>

          <button type="submit" className="btn-primary" disabled={loading} style={{ marginTop: '1rem' }}>
            {loading ? 'Executing handshake...' : (isLogin ? 'Decrypt & Enter' : 'Register Secure Sandbox')}
          </button>
        </form>

        <div className="toggle-auth">
          {isLogin ? "No clearance protocols?" : "Clearance actively logged?"} 
          <span onClick={() => { setIsLogin(!isLogin); setError(''); }}>
            {isLogin ? 'Request API Access' : 'Authenticate Console'}
          </span>
        </div>
      </div>
    </div>
  );
}
