import { useEffect, useState, useRef } from 'react';
import type { SystemStatus, WebSocketMessage } from './types';
import CameraPanel from './components/CameraPanel';
import Sidebar from './components/Sidebar';
import Pipeline from './components/Pipeline';
import EventLog from './components/EventLog';
import SetupPage from './components/SetupPage';
import LandingPage from './components/LandingPage';
import SignalDashboard from './components/SignalDashboard';
import { Wifi, WifiOff, Radio, OctagonAlert, RotateCcw } from 'lucide-react';

const INITIAL_STATUS: SystemStatus = {
  state: 'detecting_objects',
  objects: [],
  selected_index: -1,
  selected_object: null,
  robot_connected: false,
  eeg_connected: false,
  pipeline: 'idle',
};

export default function App() {
  const [appState, setAppState] = useState<'landing' | 'setup' | 'main'>('landing');
  const [status, setStatus] = useState<SystemStatus>(INITIAL_STATUS);
  const [frame, setFrame] = useState<string | null>(null);
  const [eegSignal, setEegSignal] = useState<number[]>([]);
  const [events, setEvents] = useState<string[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  const handleEmergencyStop = async () => {
    try {
      await fetch('/api/emergency_stop', { method: 'POST' });
    } catch (err) {
      console.error('Failed to activate E-Stop', err);
    }
  };

  const handleSystemReset = async () => {
    try {
      await fetch('/api/reset_system', { method: 'POST' });
    } catch (err) {
      console.error('Failed to reset system', err);
    }
  };

  // WebSocket Connection
  useEffect(() => {
    if (appState !== 'main') return; // Only connect after setup

    const connectWebSocket = () => {
      // Use window.location.host to work with the proxy
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const wsUrl = `${protocol}//${window.location.host}/ws`;
      
      console.log('Connecting to WebSocket:', wsUrl);
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('WebSocket Connected');
        setIsConnected(true);
      };

      ws.onmessage = (event) => {
        try {
          const data: WebSocketMessage = JSON.parse(event.data);
          if (data.status) {
            const s = data.status as Partial<SystemStatus> & Record<string, unknown>;
            setStatus({
              ...INITIAL_STATUS,
              ...s,
              eeg_connected: Boolean(s.eeg_connected),
            });
          }
          if (data.frame) setFrame(data.frame);
          if (Array.isArray(data.eeg_signal) && data.eeg_signal.length > 1) setEegSignal(data.eeg_signal);
        } catch (e) {
          console.error('Failed to parse WS message', e);
        }
      };

      ws.onclose = () => {
        console.log('WebSocket Disconnected');
        setIsConnected(false);
        // Reconnect after 2s
        setTimeout(connectWebSocket, 2000);
      };

      ws.onerror = (err) => {
        console.error('WebSocket Error', err);
        ws.close();
      };

      wsRef.current = ws;
    };

    connectWebSocket();

    return () => {
      wsRef.current?.close();
    };
  }, [appState]);

  // Event Polling
  useEffect(() => {
    if (appState !== 'main') return;

    const fetchEvents = async () => {
      try {
        const res = await fetch('/api/events');
        if (res.ok) {
          const data = await res.json();
          setEvents(Array.isArray(data?.events) ? data.events : []);
        }
      } catch (e) {
        console.error('Failed to fetch events', e);
      }
    };

    const interval = setInterval(fetchEvents, 2000);
    fetchEvents(); // Initial fetch
    return () => clearInterval(interval);
  }, [appState]);

  // EEG signal polling when connected (fallback + primary for reliable waveform)
  useEffect(() => {
    if (appState !== 'main' || !status.eeg_connected) return;

    const fetchEegSignal = async () => {
      try {
        const res = await fetch('/api/eeg/signal');
        const data = await res.json().catch(() => ({}));
        if (res.ok && Array.isArray(data?.signal) && data.signal.length > 1) {
          setEegSignal(data.signal);
        } else if (res.ok && data?.debug && !window.__eegDebugLogged) {
          console.log('[EEG]', data.debug);
          (window as { __eegDebugLogged?: boolean }).__eegDebugLogged = true;
        }
      } catch (e) {
        if (!(window as { __eegFetchErrorLogged?: boolean }).__eegFetchErrorLogged) {
          console.warn('[EEG] fetch error:', e);
          (window as { __eegFetchErrorLogged?: boolean }).__eegFetchErrorLogged = true;
        }
      }
    };

    fetchEegSignal();
    const interval = setInterval(fetchEegSignal, 100);
    return () => clearInterval(interval);
  }, [appState, status.eeg_connected]);

  // Keyboard Shortcuts
  useEffect(() => {
    if (appState !== 'main') return;

    const handleKeyDown = async (e: KeyboardEvent) => {
      let cmd = '';
      if (e.key === 'Enter') cmd = 'confirm';
      if (e.key.toLowerCase() === 'a') cmd = 'prev';
      if (e.key.toLowerCase() === 'd') cmd = 'next';

      if (cmd) {
        try {
          await fetch(`/api/command?cmd=${cmd}`, { method: 'POST' });
        } catch (err) {
          console.error('Command failed', err);
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [appState]);

  if (appState === 'landing') {
    return <LandingPage onStart={() => setAppState('setup')} />;
  }

  if (appState === 'setup') {
    return <SetupPage onComplete={() => setAppState('main')} />;
  }

  return (
    <>
      <header className="header">
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <div className={`pill ${status.robot_connected ? 'connected' : 'disconnected'}`}>
            {status.robot_connected ? <Wifi size={14} /> : <WifiOff size={14} />}
            {status.robot_connected ? 'Robot Connected' : 'Robot Offline'}
          </div>
          <div className="pill live">
            <Radio size={14} className={isConnected ? 'animate-pulse' : ''} />
            Live
          </div>
        </div>

        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <div className="shortcut-hint">
            Enter · A · D
          </div>
          
          {status.state === 'emergency_stop' ? (
            <button
              onClick={handleSystemReset}
              style={{
                background: 'var(--cyan)',
                color: 'white',
                border: 'none',
                padding: '8px 16px',
                borderRadius: '8px',
                fontWeight: 700,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                animation: 'pulse 2s infinite'
              }}
            >
              <RotateCcw size={18} />
              RESET SYSTEM
            </button>
          ) : (
            <button
              onClick={handleEmergencyStop}
              style={{
                background: 'var(--rose)',
                color: 'white',
                border: 'none',
                padding: '8px 16px',
                borderRadius: '8px',
                fontWeight: 700,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 0 15px rgba(244, 63, 94, 0.4)'
              }}
            >
              <OctagonAlert size={18} />
              STOP
            </button>
          )}
        </div>
      </header>

      <main className="main-grid">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <CameraPanel frame={frame} status={status} />
          <Pipeline status={status} />
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <Sidebar status={status} />
          <SignalDashboard
            eegConnected={status.eeg_connected}
            eegSignal={eegSignal}
            eegState={status.eeg_state ?? 'normal'}
            eegMlLoaded={Boolean(status.eeg_ml_loaded)}
          />
          <EventLog events={events} />
        </div>
      </main>
    </>
  );
}
