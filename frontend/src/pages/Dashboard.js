import React, { useState, useEffect } from 'react';

const TIPS = [
  "Don't wait to think of the perfect word. Say something close and keep going.",
  "Record yourself speaking for 2 minutes every day. Your ear is your best teacher.",
  "Shadowing is the fastest way to fix your accent. Copy everything — rhythm, stress, speed.",
  "When you don't know a word, describe it: 'the thing you use to...' — that's real fluency.",
  "Phrasal verbs are not optional at B2. Pick up, work out, look into — use them daily.",
];

const STREAK_KEY = 'agent_streak';
const LAST_VISIT_KEY = 'agent_last_visit';

export default function Dashboard({ onNavigate }) {
  const [streak, setStreak] = useState(0);
  const [tip] = useState(TIPS[Math.floor(Math.random() * TIPS.length)]);

  useEffect(() => {
    const today = new Date().toDateString();
    const lastVisit = localStorage.getItem(LAST_VISIT_KEY);
    const currentStreak = parseInt(localStorage.getItem(STREAK_KEY) || '0');

    if (lastVisit === today) {
      setStreak(currentStreak);
    } else {
      const yesterday = new Date(Date.now() - 86400000).toDateString();
      const newStreak = lastVisit === yesterday ? currentStreak + 1 : 1;
      setStreak(newStreak);
      localStorage.setItem(STREAK_KEY, newStreak);
      localStorage.setItem(LAST_VISIT_KEY, today);
    }
  }, []);

  const modules = [
    {
      id: 'conversation',
      icon: '💬',
      title: 'Conversation',
      desc: 'Chat with Alex or roleplay real scenarios. Voice or text.',
      action: 'Start talking',
      color: '#6c63ff',
      glow: 'rgba(108,99,255,0.15)',
    },
    {
      id: 'listening',
      icon: '🎧',
      title: 'Listening Lab',
      desc: 'Watch short videos, read subtitles, and shadow the speaker.',
      action: 'Browse videos',
      color: '#00d4aa',
      glow: 'rgba(0,212,170,0.15)',
    },
    {
      id: 'reading',
      icon: '📖',
      title: 'Reading Sprint',
      desc: 'Read a 2-min text and answer comprehension questions.',
      action: 'Start reading',
      color: '#ffd60a',
      glow: 'rgba(255,214,10,0.12)',
    },
  ];

  return (
    <div style={{ padding: '36px', maxWidth: 820 }}>
      {/* Header */}
      <div style={{ marginBottom: 36 }}>
        <h1 style={{
          fontFamily: 'var(--font-display)',
          fontSize: 36,
          fontWeight: 800,
          letterSpacing: '-1px',
          lineHeight: 1.1,
          marginBottom: 8,
        }}>
          Good{getTimeOfDay()}, let's<br />
          <span style={{ color: 'var(--accent)' }}>practice English.</span>
        </h1>
        <p style={{ color: 'var(--text-muted)', fontSize: 15 }}>
          You're at <strong style={{ color: 'var(--accent2)' }}>B1/B2</strong> — keep pushing.
        </p>
      </div>

      {/* Streak */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: 12,
        background: 'var(--surface)',
        border: '1px solid var(--border)',
        borderRadius: 'var(--radius)',
        padding: '14px 20px',
        marginBottom: 32,
        width: 'fit-content',
      }}>
        <span style={{ fontSize: 28 }}>🔥</span>
        <div>
          <p style={{ fontFamily: 'var(--font-display)', fontSize: 20, fontWeight: 700 }}>
            {streak} day{streak !== 1 ? 's' : ''} streak
          </p>
          <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>Come back tomorrow to keep it going</p>
        </div>
      </div>

      {/* Modules */}
      <div style={{ display: 'grid', gap: 16, marginBottom: 32 }}>
        {modules.map(mod => (
          <div
            key={mod.id}
            style={{
              background: 'var(--surface)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius-lg)',
              padding: '22px 24px',
              display: 'flex',
              alignItems: 'center',
              gap: 20,
              cursor: 'pointer',
              transition: 'all 0.2s',
            }}
            onClick={() => onNavigate(mod.id)}
            onMouseEnter={e => {
              e.currentTarget.style.borderColor = mod.color;
              e.currentTarget.style.background = mod.glow;
            }}
            onMouseLeave={e => {
              e.currentTarget.style.borderColor = 'var(--border)';
              e.currentTarget.style.background = 'var(--surface)';
            }}
          >
            <span style={{
              fontSize: 32,
              width: 56,
              height: 56,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              background: 'var(--surface2)',
              borderRadius: 'var(--radius)',
              flexShrink: 0,
            }}>{mod.icon}</span>
            <div style={{ flex: 1 }}>
              <p style={{
                fontFamily: 'var(--font-display)',
                fontSize: 17,
                fontWeight: 700,
                marginBottom: 3,
              }}>{mod.title}</p>
              <p style={{ fontSize: 13, color: 'var(--text-muted)', lineHeight: 1.4 }}>{mod.desc}</p>
            </div>
            <button
              className="btn btn-secondary"
              style={{ fontSize: 13, padding: '8px 16px', whiteSpace: 'nowrap' }}
            >
              {mod.action} →
            </button>
          </div>
        ))}
      </div>

      {/* Daily tip */}
      <div style={{
        background: 'rgba(108,99,255,0.06)',
        border: '1px solid rgba(108,99,255,0.2)',
        borderRadius: 'var(--radius)',
        padding: '16px 20px',
      }}>
        <p style={{ fontSize: 12, color: 'var(--accent)', fontWeight: 600, marginBottom: 4, textTransform: 'uppercase', letterSpacing: '0.8px' }}>
          💡 Daily tip
        </p>
        <p style={{ fontSize: 14, color: 'var(--text)', lineHeight: 1.6 }}>{tip}</p>
      </div>
    </div>
  );
}

function getTimeOfDay() {
  const h = new Date().getHours();
  if (h < 12) return ' morning';
  if (h < 18) return ' afternoon';
  return ' evening';
}
