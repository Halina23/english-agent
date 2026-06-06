import React, { useState } from 'react';
import axios from 'axios';

const API = 'http://localhost:8000';

const TOPICS = [
  { id: 'daily_life', label: 'Daily Life', icon: '🏠' },
  { id: 'technology', label: 'Technology', icon: '💻' },
  { id: 'environment', label: 'Environment', icon: '🌱' },
  { id: 'health', label: 'Health', icon: '💪' },
  { id: 'travel', label: 'Travel', icon: '✈️' },
  { id: 'food_culture', label: 'Food & Culture', icon: '🍜' },
  { id: 'career', label: 'Career', icon: '💼' },
  { id: 'pop_culture', label: 'Pop Culture', icon: '🎬' },
];

export default function ReadingPage() {
  const [topic, setTopic] = useState('');
  const [reading, setReading] = useState(null);
  const [answers, setAnswers] = useState(['', '', '']);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [phase, setPhase] = useState('select'); // select | read | answer | result

  const generateReading = async (t) => {
    setTopic(t);
    setLoading(true);
    setResult(null);
    setAnswers(['', '', '']);
    setPhase('read');
    try {
      const res = await axios.get(`${API}/reading/generate/${t}`);
      setReading(res.data);
    } catch {
      setReading(null);
      setPhase('select');
    }
    setLoading(false);
  };

  const submitAnswers = async () => {
    if (!reading) return;
    setLoading(true);
    try {
      const res = await axios.post(`${API}/reading/evaluate`, {
        text: reading.text,
        questions: reading.questions,
        answers,
      });
      setResult(res.data);
      setPhase('result');
    } catch {
      setResult(null);
    }
    setLoading(false);
  };

  const reset = () => {
    setPhase('select');
    setReading(null);
    setResult(null);
    setAnswers(['', '', '']);
    setTopic('');
  };

  const scoreClass = (score) => {
    const n = parseInt(score);
    if (n >= 3) return 'score-high';
    if (n >= 2) return 'score-mid';
    return 'score-low';
  };

  if (phase === 'select') {
    return (
      <div style={{ padding: '36px', maxWidth: 700 }}>
        <h1 style={{
          fontFamily: 'var(--font-display)', fontSize: 28,
          fontWeight: 800, letterSpacing: '-0.5px', marginBottom: 8
        }}>Reading Sprint</h1>
        <p style={{ color: 'var(--text-muted)', marginBottom: 32, fontSize: 14 }}>
          2-minute reads on topics you care about. Read, then answer 3 questions.
        </p>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
          {TOPICS.map(t => (
            <button
              key={t.id}
              onClick={() => generateReading(t.id)}
              style={{
                background: 'var(--surface)',
                border: '1px solid var(--border)',
                borderRadius: 'var(--radius-lg)',
                padding: '20px',
                cursor: 'pointer',
                text: 'left',
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                transition: 'all 0.15s',
                fontFamily: 'var(--font-body)',
              }}
              onMouseEnter={e => {
                e.currentTarget.style.borderColor = 'var(--accent)';
                e.currentTarget.style.background = 'rgba(108,99,255,0.06)';
              }}
              onMouseLeave={e => {
                e.currentTarget.style.borderColor = 'var(--border)';
                e.currentTarget.style.background = 'var(--surface)';
              }}
            >
              <span style={{ fontSize: 28 }}>{t.icon}</span>
              <span style={{ fontSize: 15, fontWeight: 600, color: 'var(--text)' }}>{t.label}</span>
            </button>
          ))}
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', gap: 10 }}>
        <div className="loading-dots"><span /><span /><span /></div>
        <span style={{ color: 'var(--text-muted)', fontSize: 14 }}>Generating your reading...</span>
      </div>
    );
  }

  if (phase === 'read' && reading) {
    return (
      <div style={{ padding: '36px', maxWidth: 680 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 24 }}>
          <button className="btn btn-secondary" style={{ fontSize: 13 }} onClick={reset}>← Back</button>
          <span className="tag">{reading.level}</span>
          <span className="tag">{TOPICS.find(t => t.id === topic)?.icon} {reading.topic}</span>
        </div>

        <h2 style={{
          fontFamily: 'var(--font-display)', fontSize: 24,
          fontWeight: 800, marginBottom: 20, lineHeight: 1.2
        }}>{reading.title}</h2>

        <div style={{
          background: 'var(--surface)',
          border: '1px solid var(--border)',
          borderRadius: 'var(--radius-lg)',
          padding: '28px 32px',
          marginBottom: 28,
          lineHeight: 1.9,
          fontSize: 15,
          color: 'var(--text)',
        }}>
          {reading.text}
        </div>

        <button
          className="btn btn-primary"
          style={{ fontSize: 15, padding: '12px 24px' }}
          onClick={() => setPhase('answer')}
        >
          I'm done reading → Answer questions
        </button>
      </div>
    );
  }

  if (phase === 'answer' && reading) {
    return (
      <div style={{ padding: '36px', maxWidth: 640 }}>
        <h2 style={{
          fontFamily: 'var(--font-display)', fontSize: 22, fontWeight: 800, marginBottom: 4
        }}>Comprehension Check</h2>
        <p style={{ color: 'var(--text-muted)', fontSize: 13, marginBottom: 28 }}>
          Answer in English. Don't look back at the text.
        </p>

        {reading.questions.map((q, i) => (
          <div key={q.id} style={{ marginBottom: 22 }}>
            <label style={{ display: 'block', fontSize: 14, fontWeight: 600, marginBottom: 8, color: 'var(--text)' }}>
              {i + 1}. {q.question}
            </label>
            <input
              value={answers[i]}
              onChange={e => {
                const a = [...answers];
                a[i] = e.target.value;
                setAnswers(a);
              }}
              placeholder="Type your answer..."
              style={{
                width: '100%',
                background: 'var(--surface2)',
                border: '1px solid var(--border)',
                borderRadius: 'var(--radius)',
                padding: '12px 16px',
                color: 'var(--text)',
                fontSize: 14,
                fontFamily: 'var(--font-body)',
                outline: 'none',
              }}
              onFocus={e => e.target.style.borderColor = 'var(--accent)'}
              onBlur={e => e.target.style.borderColor = 'var(--border)'}
            />
          </div>
        ))}

        <div style={{ display: 'flex', gap: 10, marginTop: 8 }}>
          <button className="btn btn-secondary" onClick={() => setPhase('read')}>← Re-read</button>
          <button
            className="btn btn-primary"
            onClick={submitAnswers}
            disabled={answers.some(a => !a.trim()) || loading}
            style={{ flex: 1 }}
          >
            {loading ? 'Evaluating...' : 'Submit answers →'}
          </button>
        </div>
      </div>
    );
  }

  if (phase === 'result' && result) {
    return (
      <div style={{ padding: '36px', maxWidth: 640 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 28 }}>
          <div className={`score-circle ${scoreClass(result.score)}`}>{result.score}</div>
          <div>
            <p style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 18 }}>
              {result.encouragement}
            </p>
            <p style={{ fontSize: 13, color: 'var(--text-muted)', marginTop: 2 }}>Score: {result.score}</p>
          </div>
        </div>

        {result.feedback?.map((fb, i) => (
          <div key={i} style={{
            background: 'var(--surface)',
            border: `1px solid ${fb.correct ? 'rgba(6,214,160,0.3)' : 'rgba(255,77,109,0.3)'}`,
            borderRadius: 'var(--radius)',
            padding: '14px 18px',
            marginBottom: 10,
          }}>
            <div style={{ display: 'flex', gap: 8, alignItems: 'flex-start' }}>
              <span>{fb.correct ? '✅' : '❌'}</span>
              <div>
                <p style={{ fontSize: 13, fontWeight: 600, marginBottom: 2 }}>Question {fb.id}</p>
                <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>{fb.comment}</p>
              </div>
            </div>
          </div>
        ))}

        {result.grammar_notes && (
          <div className="correction-box" style={{ marginBottom: 20 }}>
            🔧 <strong>Grammar notes:</strong><br />{result.grammar_notes}
          </div>
        )}

        <div style={{ display: 'flex', gap: 10, marginTop: 4 }}>
          <button className="btn btn-secondary" onClick={() => generateReading(topic)}>
            🔄 New text, same topic
          </button>
          <button className="btn btn-primary" onClick={reset}>
            ← Choose new topic
          </button>
        </div>
      </div>
    );
  }

  return null;
}
