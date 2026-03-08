import type { SystemStatus } from '../types';

interface CameraPanelProps {
  frame: string | null;
  status: SystemStatus;
}

export default function CameraPanel({ frame, status }: CameraPanelProps) {
  return (
    <div className="card" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3 style={{ margin: 0, fontSize: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-secondary)' }}>Camera Feed</h3>
        <div className="pill" style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid var(--card-border)' }}>
          {status.objects.length} Objects Detected
        </div>
      </div>

      <div className="camera-container">
        {status.state === 'emergency_stop' && (
          <div style={{
            position: 'absolute',
            inset: 0,
            background: 'rgba(244, 63, 94, 0.2)',
            zIndex: 10,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            backdropFilter: 'blur(2px)',
            border: '4px solid var(--rose)'
          }}>
            <div style={{
              background: 'var(--rose)',
              color: 'white',
              padding: '1rem 2rem',
              borderRadius: '12px',
              fontWeight: 800,
              fontSize: '1.5rem',
              boxShadow: '0 0 30px rgba(0,0,0,0.5)',
              textTransform: 'uppercase',
              letterSpacing: '0.1em'
            }}>
              EMERGENCY STOP
            </div>
          </div>
        )}
        
        {frame ? (
          <img 
            src={`data:image/jpeg;base64,${frame}`} 
            alt="Camera Feed" 
            className="camera-feed" 
          />
        ) : (
          <div className="camera-placeholder">
            <div className="spinner"></div>
            <span>Connecting to Vision System...</span>
          </div>
        )}
        
        {/* Overlay Bounding Boxes (Optional Visualization) */}
        {frame && status.objects.map((obj, i) => {
          const bbox = obj.bbox;
          if (!bbox || bbox.length < 4) return null;
          const [x, y, w, h] = bbox;
          const frameW = 640;
          const frameH = 480;
          const leftPct = (x / frameW) * 100;
          const topPct = (y / frameH) * 100;
          const widthPct = (w / frameW) * 100;
          const heightPct = (h / frameH) * 100;
          return (
            <div
              key={i}
              style={{
                position: 'absolute',
                left: `${leftPct}%`,
                top: `${topPct}%`,
                width: `${widthPct}%`,
                height: `${heightPct}%`,
                border: `2px solid ${i === status.selected_index ? 'var(--cyan)' : 'rgba(255,255,255,0.5)'}`,
                boxShadow: i === status.selected_index ? '0 0 10px var(--cyan)' : 'none',
                pointerEvents: 'none',
                transition: 'all 0.2s ease'
              }}
            >
              <span style={{
                position: 'absolute',
                top: '-20px',
                left: 0,
                background: i === status.selected_index ? 'var(--cyan)' : 'rgba(0,0,0,0.5)',
                color: 'white',
                fontSize: '10px',
                padding: '2px 4px',
                borderRadius: '2px'
              }}>
                {obj.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
