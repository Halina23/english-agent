import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';

const API = 'http://localhost:8000';

const TOPICS = [
  { id: 'news', label: 'News', icon: '📰' },
  { id: 'tech', label: 'Technology', icon: '💻' },
  { id: 'science', label: 'Science', icon: '🔬' },
  { id: 'travel', label: 'Travel', icon: '✈️' },
  { id: 'business', label: 'Business', icon: '📊' },
  { id: 'culture', label: 'Culture', icon: '🌍' },
  { id: 'food', label: 'Food', icon: '🍕' },
  { id: 'sports', label: 'Sports', icon: '⚽' },
];

export default function ListeningPage() {
  const [topic, setTopic] = useState('tech');
  const [videos, setVideos] = useState([]);
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [transcript, setTranscript] = useState([]);
  const [activeLine, setActiveLine] = useState(0);
  const [loadingVideos, setLoadingVideos] = useState(false);
  const [loadingTranscript, setLoadingTranscript] = useState(false);

  // Shadowing
  const [shadowMode, setShadowMode] = useState(false);
  const [recording, setRecording] = useState(false);
  const [shadowResult, setShadowResult] = useState(null);
  const [shadowingLine, setShadowingLine] = useState(null);

  const mediaRecorder = useRef(null);
  const audioChunks = useRef([]);
  const playerRef = useRef(null);
  const intervalRef = useRef(null);

  const loadVideos = async (t) => {
    setLoadingVideos(true);
    setSelectedVideo(null);
    setTranscript([]);
    try {
      const res = await axios.get(`${API}/listening/videos/${t}`);
      setVideos(res.data.videos || []);
    } catch {
      setVideos([]);
    }
    setLoadingVideos(false);
  };

  useEffect(() => { loadVideos(topic); }, [topic]);

  const selectVideo = async (video) => {
    setSelectedVideo(video);
    setShadowResult(null);
    setShadowMode(false);
    setLoadingTranscript(true);
    try {
      const res = await axios.get(`${API}/listening/transcript/${video.id}`);
      setTranscript(res.data.transcript || []);
    } catch {
      setTranscript([]);
    }
    setLoadingTranscript(false);
  };

  // Sync subtitles — poll YouTube player time
  useEffect(() => {
    if (!selectedVideo || !transcript.length) return;
    intervalRef.current = setInterval(() => {
      if (playerRef.current?.getCurrentTime) {
        const t = playerRef.current.getCurrentTime();
        const idx = transcript.findIndex((line, i) =>
          t >= line.start && (i === transcript.length - 1 || t < transcript[i + 1].start)
        );
        if (idx !== -1) setActiveLine(idx);
      }
    }, 200);
    return () => clearInterval(intervalRef.current);
  }, [selectedVideo, transcript]);

  const startShadowing = (line) => {
    setShadowingLine(line);
    setShadowResult(null);
    startRecording();
  };

  const startRecording = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder.current = new MediaRecorder(stream);
    audioChunks.current = [];
    mediaRecorder.current.ondataavailable = e => audioChunks.current.push(e.data);
    mediaRecorder.current.onstop = handleShadowStop;
    mediaRecorder.current.start();
    setRecording(true);
  };

  const stopRecording = () => {
    mediaRecorder.current?.stop();
    setRecording(false);
  };

  const handleShadowStop = async () => {
    const blob = new Blob(audioChunks.current, { type: 'audio/webm' });
    const reader = new FileReader();
    reader.onloadend = async () => {
      const base64 = reader.result.split(',')[1];
      try {
        const res = await axios.post(`${API}/listening/shadow`, {
          original_text: shadowingLine?.text || '',
          audio_base64: base64,
        });
        setShadowResult(res.data);
      } catch (err) {
        setShadowResult({ error: 'Could not evaluate. Check backend connection.' });
      }
    };
    reader.readAsDataURL(blob);
  };

  const scoreClass = (score) => {
    if (score >= 75) return 'score-high';
    if (score >= 50) return 'score-mid';
    return 'score-low';
  };

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      {/* Left panel - video list */}
      <div style={{
        width: 280,
        borderRight: '1px solid var(--border)',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
      }}>
        {/* Topic tabs */}
        <div style={{ padding: '16px 12px', borderBottom: '1px solid var(--border)' }}>
          <p style={{ fontSize: 12, color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: 8 }}>Topic</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {TOPICS.map(t => (
              <button
                key={t.id}
                onClick={() => setTopic(t.id)}
                style={{
                  padding: '5px 10px', borderRadius: 20, fontSize: 12,
                  border: `1px solid ${topic === t.id ? 'var(--accent2)' : 'var(--border)'}`,
                  background: topic === t.id ? 'rgba(0,212,170,0.12)' : 'var(--surface2)',
                  color: topic === t.id ? 'var(--accent2)' : 'var(--text-muted)',
                  cursor: 'pointer', fontFamily: 'var(--font-body)',
                }}
              >
                {t.icon} {t.label}
              </button>
            ))}
          </div>
        </div>

        {/* Video list */}
        <div style={{ flex: 1, overflowY: 'auto', padding: 12 }}>
          {loadingVideos ? (
            <div style={{ padding: 20, textAlign: 'center', color: 'var(--text-dim)' }}>
              <div className="loading-dots" style={{ justifyContent: 'center' }}><span /><span /><span /></div>
            </div>
          ) : videos.length === 0 ? (
            <p style={{ fontSize: 13, color: 'var(--text-dim)', padding: 12 }}>
              No videos found. Set YOUTUBE_API_KEY in .env to enable search.
            </p>
          ) : (
            videos.map(v => (
              <div
                key={v.id}
                onClick={() => selectVideo(v)}
                style={{
                  padding: '10px',
                  borderRadius: 'var(--radius)',
                  cursor: 'pointer',
                  marginBottom: 8,
                  border: `1px solid ${selectedVideo?.id === v.id ? 'var(--accent)' : 'transparent'}`,
                  background: selectedVideo?.id === v.id ? 'var(--accent-glow)' : 'transparent',
                  transition: 'all 0.15s',
                }}
                onMouseEnter={e => { if (selectedVideo?.id !== v.id) e.currentTarget.style.background = 'var(--surface2)'; }}
                onMouseLeave={e => { if (selectedVideo?.id !== v.id) e.currentTarget.style.background = 'transparent'; }}
              >
                <img
                  src={v.thumbnail}
                  alt={v.title}
                  style={{ width: '100%', borderRadius: 8, marginBottom: 6, aspectRatio: '16/9', objectFit: 'cover' }}
                />
                <p style={{ fontSize: 12, fontWeight: 600, lineHeight: 1.3, marginBottom: 2 }}>{v.title}</p>
                <p style={{ fontSize: 11, color: 'var(--text-dim)' }}>{v.channel} · {Math.round(v.duration / 60)}min</p>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Main area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        {!selectedVideo ? (
          <div style={{ margin: 'auto', textAlign: 'center', color: 'var(--text-dim)' }}>
            <div style={{ fontSize: 48, marginBottom: 12 }}>🎧</div>
            <p style={{ fontSize: 15, color: 'var(--text-muted)' }}>Select a video to start</p>
            <p style={{ fontSize: 13, marginTop: 4 }}>Subtitles sync automatically</p>
          </div>
        ) : (
          <>
            {/* YouTube embed */}
            <div style={{ padding: '20px 24px 0' }}>
              <div style={{ background: '#000', borderRadius: 'var(--radius)', overflow: 'hidden', aspectRatio: '16/9', maxHeight: 280 }}>
                <iframe
                  width="100%"
                  height="100%"
                  src={`https://www.youtube.com/embed/${selectedVideo.id}?enablejsapi=1`}
                  title={selectedVideo.title}
                  frameBorder="0"
                  allowFullScreen
                  style={{ display: 'block' }}
                />
              </div>
              <div style={{ marginTop: 10, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                  <p style={{ fontSize: 14, fontWeight: 600 }}>{selectedVideo.title}</p>
                  <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>{selectedVideo.channel}</p>
                </div>
                <button
                  className="btn btn-secondary"
                  style={{ fontSize: 12 }}
                  onClick={() => setShadowMode(v => !v)}
                >
                  {shadowMode ? '✕ Exit Shadow Mode' : '🎤 Shadow Mode'}
                </button>
              </div>
            </div>

            {/* Transcript */}
            <div style={{ flex: 1, overflowY: 'auto', padding: '16px 24px' }}>
              {loadingTranscript ? (
                <div className="loading-dots"><span /><span /><span /></div>
              ) : transcript.length === 0 ? (
                <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>No transcript available for this video.</p>
              ) : (
                transcript.map((line, i) => (
                  <div
                    key={i}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 10,
                      padding: '6px 8px',
                      borderRadius: 8,
                      marginBottom: 2,
                      background: i === activeLine ? 'rgba(0,212,170,0.08)' : 'transparent',
                      borderLeft: i === activeLine ? '2px solid var(--accent2)' : '2px solid transparent',
                      transition: 'all 0.2s',
                    }}
                  >
                    <span style={{ fontSize: 11, color: 'var(--text-dim)', minWidth: 36 }}>
                      {Math.floor(line.start / 60)}:{String(Math.floor(line.start % 60)).padStart(2, '0')}
                    </span>
                    <span style={{
                      fontSize: 14,
                      color: i === activeLine ? 'var(--text)' : 'var(--text-muted)',
                      flex: 1,
                      lineHeight: 1.5,
                    }}>
                      {line.text}
                    </span>
                    {shadowMode && (
                      <button
                        onClick={() => startShadowing(line)}
                        disabled={recording}
                        style={{
                          background: 'none', border: '1px solid var(--border)',
                          borderRadius: 6, padding: '2px 8px', fontSize: 11,
                          color: 'var(--text-muted)', cursor: 'pointer',
                        }}
                      >
                        🎤
                      </button>
                    )}
                  </div>
                ))
              )}
            </div>

            {/* Shadowing bar */}
            {shadowMode && (
              <div style={{
                padding: '14px 24px',
                borderTop: '1px solid var(--border)',
                background: 'var(--surface)',
                display: 'flex',
                alignItems: 'center',
                gap: 14,
              }}>
                {shadowingLine && (
                  <div style={{ flex: 1 }}>
                    <p style={{ fontSize: 12, color: 'var(--text-dim)', marginBottom: 2 }}>Shadowing:</p>
                    <p style={{ fontSize: 14, fontStyle: 'italic', color: 'var(--text-muted)' }}>"{shadowingLine.text}"</p>
                  </div>
                )}
                <button
                  className={`btn-record ${recording ? 'recording' : ''}`}
                  onClick={recording ? stopRecording : () => shadowingLine && startShadowing(shadowingLine)}
                >
                  {recording ? '⏹' : '🎤'}
                </button>
                {!shadowingLine && !recording && (
                  <p style={{ fontSize: 13, color: 'var(--text-dim)' }}>Click 🎤 next to a line to practice</p>
                )}
              </div>
            )}

            {/* Shadow result */}
            {shadowResult && (
              <div style={{
                margin: '0 24px 16px',
                background: 'var(--surface2)',
                border: '1px solid var(--border)',
                borderRadius: 'var(--radius)',
                padding: '16px',
              }}>
                {shadowResult.error ? (
                  <p style={{ color: 'var(--danger)', fontSize: 13 }}>{shadowResult.error}</p>
                ) : (
                  <div style={{ display: 'flex', gap: 16, alignItems: 'flex-start', flexWrap: 'wrap' }}>
                    <div className={`score-circle ${scoreClass(shadowResult.similarity_score)}`}>
                      {shadowResult.similarity_score}%
                    </div>
                    <div style={{ flex: 1 }}>
                      <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 4 }}>You said: <em>"{shadowResult.user_transcription}"</em></p>
                      {shadowResult.well_done && <p style={{ fontSize: 13, color: 'var(--success)', marginBottom: 4 }}>✅ {shadowResult.well_done}</p>}
                      {shadowResult.practice_tip && <p style={{ fontSize: 13, color: 'var(--warning)' }}>💡 {shadowResult.practice_tip}</p>}
                    </div>
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
