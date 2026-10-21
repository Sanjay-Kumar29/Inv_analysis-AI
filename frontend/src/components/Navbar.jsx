import React from 'react';
import { Search, ScrollText, TrendingUp, Bot } from 'lucide-react';

export default function Navbar({ activeTab, onSelectTab }) {
  const navItems = [
    { id: 'research', label: 'Research Terminal', icon: Search },
    { id: 'history', label: 'History Database', icon: ScrollText },
    { id: 'sentiment', label: 'Sentiment Trends', icon: TrendingUp },
  ];

  return (
    <aside className="sidebar">
      <div className="brand-header">
        <span className="brand-icon">🤖</span>
        <div>
          <div className="brand-title">AlphaIntelligence</div>
          <div className="brand-subtitle">Investment Agent</div>
        </div>
      </div>

      <nav className="nav-menu">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              className={`nav-item ${isActive ? 'active' : ''}`}
              onClick={() => onSelectTab(item.id)}
            >
              <Icon size={18} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <p>LangGraph + Gemini 2.5</p>
        <p style={{ marginTop: '0.25rem', fontSize: '0.75rem', opacity: 0.7 }}>
          FastAPI + MongoDB Atlas
        </p>
      </div>
    </aside>
  );
}
