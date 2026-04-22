import React, { useState, useEffect } from 'react';

export default function ThemeToggle() {
  const [theme, setTheme] = useState('dark');

  useEffect(() => {
    // Check initial theme from system or local storage if needed, for now default dark
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme(prev => prev === 'dark' ? 'light' : 'dark');
  };

  return (
    <button 
      onClick={toggleTheme} 
      style={{
        background: 'var(--bg-card)',
        border: '1px solid var(--border)',
        color: 'var(--text-primary)',
        padding: '0.4rem 0.8rem',
        borderRadius: '3px',
        cursor: 'pointer',
        fontFamily: 'var(--font-mono)',
        fontSize: '0.8rem',
        display: 'flex',
        alignItems: 'center',
        gap: '0.5rem',
        transition: 'all var(--transition-fast)'
      }}
      onMouseEnter={e => {
        e.currentTarget.style.borderColor = 'var(--cyan)';
        e.currentTarget.style.color = 'var(--cyan)';
      }}
      onMouseLeave={e => {
        e.currentTarget.style.borderColor = 'var(--border)';
        e.currentTarget.style.color = 'var(--text-primary)';
      }}
    >
      <span style={{ fontSize: '1.2rem' }}>
        {theme === 'dark' ? '☀' : '☾'}
      </span>
      {theme === 'dark' ? 'ANALYTICAL MODE' : 'TACTICAL MODE'}
    </button>
  );
}
