
interface EventLogProps {
  events?: string[];
}

export default function EventLog({ events = [] }: EventLogProps) {
  const safeEvents = Array.isArray(events) ? events : [];
  return (
    <div className="card" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem', flex: 1 }}>
      <h3 style={{ margin: 0, fontSize: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-secondary)' }}>Event Log</h3>
      <div className="event-log">
        {safeEvents.length === 0 ? (
          <div style={{ fontStyle: 'italic', opacity: 0.5, padding: '0.5rem' }}>No events yet...</div>
        ) : (
          safeEvents.map((event, i) => (
            <div key={i} className="event-item">
              <span style={{ color: 'var(--cyan)', marginRight: '10px', fontWeight: 'bold' }}>&gt;</span>
              {event}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
