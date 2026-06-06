import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';

const API = 'http://localhost:8000';

const SCENARIOS = [
  { id: 'free', label: 'Free Chat', icon: '💬' },
  { id: 'job_interview', label: 'Job Interview', icon: '💼' },
  { id: 'restaurant', label: 'Restaurant', icon: '🍽️' },
  { id: 'travel', label: 'Traveling', icon: '✈️' },
  { id: 'tech_support', label: 'Tech Support', icon: '💻' },
  { id: 'small_talk', label: 'Small Talk', icon: '☕' },
  { id: 'debate', label: 'Debate', icon: '🤖' },
  { id: 'storytelling', label: 'Storytelling', icon: '📖' },
];

export default function ConversationPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [recording, setRecording] = useState(false);
  const [scenario, setScenario] = useState('free');
  const [voice, setVoice] = useState('jenny');
  const [ttsEnabled, setTtsEnabled] = useState(true);
  const [scenarioData, setScenarioData] = useState(null);

  const mediaRecorder = useRef(null);
  const audioChunks = useRef([]);
  const messagesEnd = useRef(null);
  const audioRef = useRef(null);

  useEffect(() => {
    // Load scenarios
    axios.get(`${API}/conversation/scenarios`).then(r => setScenarioData(r.data.scenarios)).catch(() => {});
  }, []);

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const getMode = () => {
    if (!scenarioData) return 'FREE CHAT';
    const s = scenarioData.find(s => s.id === scenario);
    return s ? s.id.toUpperCase().replace('_', ' ') : 'FREE CHAT';
  };

  const sendMessage = async (text) => {
    if (!text.trim()) return;
    const userMsg = { role: 'user', content: text };
    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setInput('');
    setLoading(true);

    try {
      const res = await axios.post(`${API}/conversation/chat`, {
        messages: newMessages,
        mode: getMode(),
        voice,
        tts_enabled: ttsEnabled,
      });

      const assistantMsg = {
        role: 'assistant',
        content: res.data.text,
        audio: res.data.audio,
      };
      setMessages(prev => [...prev, assistantMsg]);

      if (res.data.audio) {
        playAudio(res.data.audio);
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: '⚠️ Could not connect to backend. Make sure the server is running on port 8000.'
      }]);
    }
    setLoading(false);
  };

  const playAudio = (base64) => {
    const blob = new Blob([Uint8Array.from(atob(base64), c => c.charCodeAt(0))], { type: 'audio/mp3' });
    const url = URL.createObjectURL(blob);
    if (audioRef.current) {
      audioRef.current.src = url;
      audioRef.current.play();
    }
  };

  const startRecording = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder.current = new MediaRecorder(stream);
    audioChunks.current = [];
    mediaRecorder.current.ondataavailable = e => audioChunks.current.push(e.data);
    mediaRecorder.current.onstop = handleRecordingStop;
    mediaRecorder.current.start();
    setRecording(true);
  };

  const stopRecording = () => {
    mediaRecorder.current?.stop();
    setRecording(false);
  };

  const handleRecordingStop = async () => {
    const blob = new Blob(audioChunks.current, { type: 'audio/webm' });
    const reader = new FileReader();
    reader.onloadend = async () => {
      const base64 = reader.result.split(',')[1];
      setLoading(true);
      try {
        const res = await axios.post(`${API}/conversation/transcribe`, { audio_base64: base64 });
        if (res.data.text) {
          await sendMessage(res.data.text);
        }
      } catch {
        setLoading(false);
      }
    };
    reader.readAsDataURL(blob);
  };

  const renderMessage = (msg, idx) => {
    const parts = msg.content.split('---');
    const mainText = parts[0].trim();
    const correction = parts.slice(1).join('---').trim();

    return (
      <div
        key={idx}
        style={{
          display: 'flex',
          flexDirection: msg.role === 'user' ? 'row-reverse' : 'row',
          gap: 10,
          marginBottom: 16,
          alignItems: 'flex-start',
        }}
      >
        <div style={{
          width: 32, height: 32, borderRadius: '50%',
          background: msg.role === 'user' ? 'var(--accent)' : 'var(--surface2)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 14, flexShrink: 0,
        }}>
          {msg.role === 'user' ? '👤' : '🤖'}
        </div>
        <div style={{ maxWidth: '72%' }}>
          <div style={{
            background: msg.role === 'user' ? 'var(--accent)' : 'var(--surface2)',
            color: 'var(--text)',
            borderRadius: msg.role === 'user' ? '16px 4px 16px 16px' : '4px 16px 16px 16px',
            padding: '12px 16px',
            fontSize: 14,
            lineHeight: 1.6,
            whiteSpace: 'pre-wrap',
          }}>
            {mainText}
          </div>
          {correction && (
            <div className="correction-box">
              {correction}
            </div>
          )}
          {msg.audio && (
            <button
              className="btn btn-secondary"
              style={{ marginTop: 6, fontSize: 12, padding: '4px 12px' }}
              onClick={() => playAudio(msg.audio)}
            >
              🔊 Play again
            </button>
          )}
        </div>
      </div>
    );
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      <audio ref={audioRef} style={{ display: 'none' }} />

      {/* Header */}
      <div style={{
        padding: '20px 24px',
        borderBottom: '1px solid var(--border)',
        display: 'flex',
        alignItems: 'center',
        gap: 16,
        background: 'var(--surface)',
      }}>
        <div style={{ flex: 1 }}>
          <h2 style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 18 }}>
            Conversation
          </h2>
          <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>
            {ttsEnabled ? '🔊 Voice enabled' : '🔇 Text only'} · Alex ({voice})
          </p>
        </div>

        {/* Voice toggle */}
        <button
          className={`btn ${ttsEnabled ? 'btn-secondary' : 'btn-secondary'}`}
          style={{ fontSize: 13 }}
          onClick={() => setTtsEnabled(v => !v)}
        >
          {ttsEnabled ? '🔊' : '🔇'}
        </button>

        {/* Voice selector */}
        <select
          value={voice}
          onChange={e => setVoice(e.target.value)}
          style={{
            background: 'var(--surface2)', color: 'var(--text)',
            border: '1px solid var(--border)', borderRadius: 'var(--radius)',
            padding: '8px 12px', fontSize: 13, cursor: 'pointer',
          }}
        >
          {[
            { id: 'jenny', label: '🇺🇸 Jenny (F)' },
            { id: 'guy', label: '🇺🇸 Guy (M)' },
            { id: 'aria', label: '🇺🇸 Aria (F)' },
            { id: 'ryan', label: '🇬🇧 Ryan (M)' },
            { id: 'sonia', label: '🇬🇧 Sonia (F)' },
          ].map(v => <option key={v.id} value={v.id}>{v.label}</option>)}
        </select>
      </div>

      {/* Scenario selector */}
      <div style={{
        padding: '12px 24px',
        borderBottom: '1px solid var(--border)',
        display: 'flex',
        gap: 8,
        overflowX: 'auto',
        background: 'var(--surface)',
      }}>
        {SCENARIOS.map(s => (
          <button
            key={s.id}
            onClick={() => { setScenario(s.id); setMessages([]); }}
            style={{
              whiteSpace: 'nowrap',
              padding: '6px 14px',
              borderRadius: 20,
              border: `1px solid ${scenario === s.id ? 'var(--accent)' : 'var(--border)'}`,
              background: scenario === s.id ? 'var(--accent-glow)' : 'var(--surface2)',
              color: scenario === s.id ? 'var(--text)' : 'var(--text-muted)',
              cursor: 'pointer',
              fontSize: 13,
              fontFamily: 'var(--font-body)',
              transition: 'all 0.15s',
            }}
          >
            {s.icon} {s.label}
          </button>
        ))}
      </div>

      {/* Messages */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '24px', display: 'flex', flexDirection: 'column' }}>
        {messages.length === 0 && (
          <div style={{ margin: 'auto', textAlign: 'center', color: 'var(--text-dim)' }}>
            <div style={{ fontSize: 48, marginBottom: 16 }}>💬</div>
            <p style={{ fontSize: 16, color: 'var(--text-muted)' }}>
              {scenario === 'free' ? "Start a conversation in English." : `Start the scenario: ${SCENARIOS.find(s => s.id === scenario)?.label}`}
            </p>
            <p style={{ fontSize: 13, marginTop: 6 }}>Type or press the mic button to speak.</p>
          </div>
        )}

        {messages.map(renderMessage)}

        {loading && (
          <div style={{ display: 'flex', gap: 10, alignItems: 'center', marginBottom: 16 }}>
            <div style={{
              width: 32, height: 32, borderRadius: '50%',
              background: 'var(--surface2)',
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 14,
            }}>🤖</div>
            <div className="loading-dots">
              <span /><span /><span />
            </div>
          </div>
        )}
        <div ref={messagesEnd} />
      </div>

      {/* Input */}
      <div style={{
        padding: '16px 24px',
        borderTop: '1px solid var(--border)',
        background: 'var(--surface)',
        display: 'flex',
        gap: 12,
        alignItems: 'center',
      }}>
        <button
          className={`btn-record ${recording ? 'recording' : ''}`}
          onClick={recording ? stopRecording : startRecording}
          disabled={loading}
        >
          {recording ? '⏹' : '🎤'}
        </button>

        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage(input)}
          placeholder="Type in English or press the mic..."
          disabled={loading || recording}
          style={{
            flex: 1,
            background: 'var(--surface2)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius)',
            padding: '12px 16px',
            color: 'var(--text)',
            fontSize: 14,
            fontFamily: 'var(--font-body)',
            outline: 'none',
            transition: 'border-color 0.15s',
          }}
          onFocus={e => e.target.style.borderColor = 'var(--accent)'}
          onBlur={e => e.target.style.borderColor = 'var(--border)'}
        />

        <button
          className="btn btn-primary"
          onClick={() => sendMessage(input)}
          disabled={!input.trim() || loading}
        >
          Send →
        </button>
      </div>
    </div>
  );
}
