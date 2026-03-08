import type { SystemStatus } from '../types';
interface SidebarProps {
  status: SystemStatus;
}

export default function Sidebar({ status }: SidebarProps) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* System Status */}
      <div className="card" style={{ padding: '1.5rem' }}>
        <h3 style={{ margin: '0 0 1.25rem 0', fontSize: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-secondary)' }}>System Status</h3>
        
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
          <div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '6px' }}>
              State
            </div>
            <div style={{ fontSize: '1.1rem', fontWeight: 600, textTransform: 'capitalize', color: 'var(--text-primary)' }}>
              {(status.state ?? 'unknown').replace(/_/g, ' ')}
            </div>
          </div>
          
          <div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '6px' }}>
              Target
            </div>
            <div style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--cyan)', textShadow: '0 0 20px rgba(6, 182, 212, 0.3)' }}>
              {status.selected_object?.label ?? 'None'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
