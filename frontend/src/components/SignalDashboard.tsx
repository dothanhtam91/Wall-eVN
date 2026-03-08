import { useState, useMemo } from 'react';
import { Activity } from 'lucide-react';

interface SignalDashboardProps {
  eegConnected?: boolean;
  eegSignal?: number[];
  /** ML-detected state: "clench" | "normal" */
  eegState?: string;
  /** Whether ML clench model is loaded */
  eegMlLoaded?: boolean;
}

export default function SignalDashboard({ eegConnected = false, eegSignal = [], eegState = 'normal', eegMlLoaded = false }: SignalDashboardProps) {
  const [connecting, setConnecting] = useState(false);
  const [connectError, setConnectError] = useState<string | null>(null);

  const handleConnect = async () => {
    setConnecting(true);
    setConnectError(null);
    try {
      const res = await fetch('/api/eeg/connect', { method: 'POST' });
      const data = await res.json().catch(() => ({}));
      if (!data.connected) {
        setConnectError(data.error || 'Connection failed');
      }
    } catch {
      setConnectError('Cannot reach backend');
    } finally {
      setConnecting(false);
    }
  };
  const waveformPath = useMemo(() => {
    if (!eegSignal.length) return '';
    const pad = 8;
    const w = 400;
    const h = 120;
    const min = Math.min(...eegSignal);
    const max = Math.max(...eegSignal);
    const range = max - min || 1;
    const scale = (h - 2 * pad) / range;
    const step = w / Math.max(1, eegSignal.length - 1);
    return eegSignal
      .map((v, i) => {
        const x = pad + i * step;
        const y = pad + (v - min) * scale;
        return `${x} ${y}`;
      })
      .join(' ');
  }, [eegSignal]);

  const hasWaveform = eegConnected && eegSignal.length > 1;

  return (
    <div className="card" style={{ padding: '0', overflow: 'hidden', marginTop: '1.5rem', background: '#0f172a' }}>
      <div style={{ 
        padding: '12px 16px', 
        borderBottom: '1px solid rgba(255,255,255,0.1)',
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center' 
      }}>
        <h3 style={{ margin: 0, fontSize: '0.8rem', textTransform: 'uppercase', letterSpacing: '0.1em', color: 'var(--cyan)', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div style={{
            width: '6px',
            height: '6px',
            background: eegConnected ? 'var(--green)' : 'var(--text-secondary)',
            borderRadius: '50%',
            boxShadow: eegConnected ? '0 0 8px var(--green)' : 'none'
          }} />
          EEG Monitor
        </h3>
      </div>

      <div style={{
        height: 150,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'var(--text-secondary)',
        fontSize: '0.9rem',
        background: 'rgba(0,0,0,0.2)'
      }}>
        {hasWaveform ? (
          <svg
            viewBox="0 0 416 136"
            preserveAspectRatio="none"
            style={{ width: '100%', height: '100%', display: 'block' }}
          >
            <polyline
              fill="none"
              stroke="var(--cyan)"
              strokeWidth="1.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              points={waveformPath}
              style={{ filter: 'drop-shadow(0 0 4px rgba(6, 182, 212, 0.5))' }}
            />
          </svg>
        ) : eegConnected ? (
          <span>Waiting for stream...</span>
        ) : (
          <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
            <Activity size={32} style={{ opacity: 0.5 }} />
            <span>EEG disconnected</span>
            <span style={{ fontSize: '0.8rem', opacity: 0.8 }}>Run <code style={{ background: 'rgba(0,0,0,0.3)', padding: '2px 6px', borderRadius: 4 }}>muselsl stream</code> in a terminal first, then click Connect</span>
            {connectError && <span style={{ color: 'var(--rose)', fontSize: '0.8rem' }}>{connectError}</span>}
            <button
              onClick={handleConnect}
              disabled={connecting}
              style={{
                background: 'var(--violet)',
                color: 'white',
                border: 'none',
                padding: '10px 20px',
                borderRadius: 8,
                fontWeight: 600,
                cursor: connecting ? 'wait' : 'pointer',
                opacity: connecting ? 0.7 : 1
              }}
            >
              {connecting ? 'Connecting…' : 'Connect MUSE 2'}
            </button>
          </div>
        )}
      </div>

      <div style={{ 
        padding: '12px', 
        background: 'rgba(0,0,0,0.2)', 
        display: 'flex', 
        justifyContent: 'space-between',
        alignItems: 'center',
        fontSize: '0.75rem',
        color: 'var(--text-secondary)',
        fontFamily: 'monospace'
      }}>
        <span>4-CH TP9 AF7 AF8 TP10</span>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          {eegConnected && eegMlLoaded && (
            <span
              style={{
                padding: '4px 8px',
                borderRadius: 6,
                fontWeight: 600,
                background: eegState === 'clench' ? 'rgba(34, 197, 94, 0.2)' : 'rgba(100, 116, 139, 0.2)',
                color: eegState === 'clench' ? 'var(--green)' : 'var(--text-secondary)',
              }}
            >
              {eegState === 'clench' ? '⚡ CLENCH' : '○ Normal'}
            </span>
          )}
          <span>{hasWaveform ? 'LIVE' : eegConnected ? 'STREAMING' : 'OFFLINE'}</span>
        </div>
      </div>
    </div>
  );
}
