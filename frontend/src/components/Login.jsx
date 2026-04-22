import React from 'react';
import { useNavigate } from 'react-router-dom';

export default function Login() {
  const navigate = useNavigate();

  const handleStaticLogin = (role) => {
    // Pick the first mock user that matches the role just for dummy session data
    const user = { 
        id: role === 'commander' ? 'C50' : 'O21', 
        name: role === 'commander' ? 'Commander' : 'Military Officer', 
        role: role 
    };
    sessionStorage.setItem('overwatch_user', JSON.stringify(user));
    navigate('/dashboard');
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-header">
          <div className="login-badge">
            <span>◆</span> CLASSIFIED ACCESS
          </div>
          <h1 className="login-title">OVERWATCH</h1>
          <p className="login-subtitle">AI Satellite Intelligence Platform</p>
        </div>

        <div className="login-card">
          <div className="login-card-header" style={{ borderBottom: 'none', paddingBottom: '0.5rem' }}>
             <span className="dot"></span>
             SELECT CLEARANCE LEVEL
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '1rem' }}>
            <button
               className="login-btn"
               onClick={() => handleStaticLogin('commander')}
               style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '1rem' }}
            >
              <span className="role-icon" style={{ fontSize: '1.5rem' }}>⬡</span>
              LOGIN AS COMMANDER
            </button>
            <button
               className="login-btn"
               onClick={() => handleStaticLogin('military')}
               style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '1rem', borderColor: 'var(--orange)', color: 'var(--orange)', background: 'linear-gradient(135deg, rgba(234, 88, 12, 0.15), rgba(234, 88, 12, 0.05))' }}
            >
              <span className="role-icon" style={{ fontSize: '1.5rem' }}>★</span>
              LOGIN AS OFFICER
            </button>
          </div>
        </div>

        <div className="login-footer">
          ENCRYPTION: AES-256 · PROTOCOL: ZERO-TRUST · SESSION: EPHEMERAL
        </div>
      </div>
    </div>
  );
}
