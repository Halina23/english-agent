import React, { useState } from 'react';
import ConversationPage from './pages/ConversationPage';
import ListeningPage from './pages/ListeningPage';
import ReadingPage from './pages/ReadingPage';
import Dashboard from './pages/Dashboard';
import './styles/global.css';

const TABS = [
  { id: 'dashboard', label: 'Home', icon: '🏠' },
  { id: 'conversation', label: 'Conversation', icon: '💬' },
  { id: 'listening', label: 'Listening', icon: '🎧' },
  { id: 'reading', label: 'Reading', icon: '📖' },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  const pages = {
    dashboard: <Dashboard onNavigate={setActiveTab} />,
    conversation: <ConversationPage />,
    listening: <ListeningPage />,
    reading: <ReadingPage />,
  };

  return (
    <div className="app">
      <nav className="sidebar">
        <div className="logo">
          <span className="logo-icon">🇺🇸</span>
          <span className="logo-text">Alex</span>
          <span className="logo-sub">English Coach</span>
        </div>
        <ul className="nav-list">
          {TABS.map(tab => (
            <li key={tab.id}>
              <button
                className={`nav-btn ${activeTab === tab.id ? 'active' : ''}`}
                onClick={() => setActiveTab(tab.id)}
              >
                <span className="nav-icon">{tab.icon}</span>
                <span className="nav-label">{tab.label}</span>
              </button>
            </li>
          ))}
        </ul>
        <div className="sidebar-footer">
          <p className="level-badge">B1 → B2</p>
          <p className="level-label">Current Level</p>
        </div>
      </nav>
      <main className="content">
        {pages[activeTab]}
      </main>
    </div>
  );
}
