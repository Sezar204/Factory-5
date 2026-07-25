import React from 'react';
import { useNavigate } from 'react-router-dom';
import logo from '../assets/logo.svg';

interface TopNavProps {
  factoryName?: string;
  factoryId?: string;
}

export function TopNav({ factoryName, factoryId }: TopNavProps) {
  const navigate = useNavigate();
  const [isDark, setIsDark] = React.useState(
    localStorage.getItem('theme') === 'dark'
  );

  const toggleTheme = () => {
    const newTheme = isDark ? 'light' : 'dark';
    setIsDark(!isDark);
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
  };

  return (
    <nav className="top-nav">
      <div className="logo" onClick={() => navigate('/')} style={{ cursor: 'pointer' }}>
        <img src={logo} alt="AI-EOS" />
        <div>
          <span>AI-EOS</span>
          <div className="subtitle">OPERATIONAL INTELLIGENCE</div>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
        {/* اسم المصنع الحالي */}
        {factoryName && (
          <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
            🏭 {factoryName}
          </span>
        )}

        {/* زر تبديل الوضع الداكن */}
        <button
          onClick={toggleTheme}
          style={{
            background: 'none',
            border: 'none',
            fontSize: '1.25rem',
            cursor: 'pointer',
            padding: '0.25rem',
            borderRadius: '50%',
            transition: 'background 0.2s',
          }}
          onMouseEnter={(e) => e.currentTarget.style.background = 'var(--surface-hover)'}
          onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
        >
          {isDark ? '☀️' : '🌙'}
        </button>

        {/* زر العودة إلى المصانع */}
        <button
          onClick={() => navigate('/')}
          style={{
            padding: '0.4rem 1rem',
            background: 'var(--primary)',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontSize: '0.8rem',
            fontWeight: '600',
            transition: 'background 0.2s',
          }}
          onMouseEnter={(e) => e.currentTarget.style.background = 'var(--primary-dark)'}
          onMouseLeave={(e) => e.currentTarget.style.background = 'var(--primary)'}
        >
          🏠 Factory Hub
        </button>
      </div>
    </nav>
  );
}