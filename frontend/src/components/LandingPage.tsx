import React from 'react';
import { Brain, Activity, Eye, ShieldCheck, Play, Github } from 'lucide-react';

interface LandingPageProps {
  onStart: () => void;
}

export default function LandingPage({ onStart }: LandingPageProps) {
  return (
    <div style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      flexDirection: 'column', 
      alignItems: 'center', 
      justifyContent: 'center',
      padding: '2rem',
      position: 'relative',
      overflow: 'hidden'
    }}>
      {/* Background Elements */}
      <div style={{
        position: 'absolute',
        top: '20%',
        left: '10%',
        width: '300px',
        height: '300px',
        background: 'radial-gradient(circle, rgba(6, 182, 212, 0.1) 0%, transparent 70%)',
        borderRadius: '50%',
        filter: 'blur(40px)',
        zIndex: -1
      }} />
      <div style={{
        position: 'absolute',
        bottom: '20%',
        right: '10%',
        width: '400px',
        height: '400px',
        background: 'radial-gradient(circle, rgba(139, 92, 246, 0.1) 0%, transparent 70%)',
        borderRadius: '50%',
        filter: 'blur(40px)',
        zIndex: -1
      }} />

      <div style={{ textAlign: 'center', maxWidth: '800px', marginBottom: '4rem' }}>
        <div style={{ 
          display: 'inline-flex', 
          alignItems: 'center', 
          gap: '8px', 
          padding: '8px 16px', 
          background: 'rgba(255,255,255,0.05)', 
          borderRadius: '9999px', 
          border: '1px solid var(--card-border)',
          marginBottom: '2rem',
          fontSize: '0.9rem',
          color: 'var(--cyan)'
        }}>
          <Brain size={16} />
          <span>Wall-eVN Interface</span>
        </div>
        
        <h1 className="gradient-text" style={{ fontSize: '4rem', fontWeight: 800, lineHeight: 1.1, marginBottom: '1.5rem', letterSpacing: '-0.02em' }}>
          Control Reality with<br />Your Mind & Gaze
        </h1>
        
        <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', lineHeight: 1.6, maxWidth: '600px', margin: '0 auto', marginBottom: '2.5rem' }}>
          A shared-autonomy robotics platform combining EEG signals and eye tracking for hands-free control.
        </p>

        <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
          <button 
            onClick={onStart}
            style={{
              background: 'linear-gradient(135deg, var(--cyan), var(--violet))',
              color: 'white',
              border: 'none',
              padding: '16px 32px',
              borderRadius: '12px',
              fontSize: '1.1rem',
              fontWeight: 700,
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '10px',
              boxShadow: '0 0 30px rgba(139, 92, 246, 0.4)',
              transition: 'transform 0.2s ease, box-shadow 0.2s ease'
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.transform = 'translateY(-2px)';
              e.currentTarget.style.boxShadow = '0 10px 40px rgba(139, 92, 246, 0.6)';
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.transform = 'translateY(0)';
              e.currentTarget.style.boxShadow = '0 0 30px rgba(139, 92, 246, 0.4)';
            }}
          >
            <Play size={20} fill="currentColor" /> Watch Demo
          </button>

          <a 
            href="https://github.com" 
            target="_blank" 
            rel="noopener noreferrer"
            style={{
              background: 'rgba(255,255,255,0.05)',
              color: 'white',
              border: '1px solid var(--card-border)',
              padding: '16px 32px',
              borderRadius: '12px',
              fontSize: '1.1rem',
              fontWeight: 600,
              cursor: 'pointer',
              display: 'inline-flex',
              alignItems: 'center',
              gap: '10px',
              textDecoration: 'none',
              transition: 'background 0.2s ease'
            }}
            onMouseOver={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.1)'}
            onMouseOut={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.05)'}
          >
            <Github size={20} /> View GitHub
          </a>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '2rem', maxWidth: '1200px', width: '100%', marginBottom: '2rem', zIndex: 1 }}>
        <FeatureCard 
          icon={<Eye size={32} color="var(--cyan)" />}
          title="Gaze Selection"
          description="Look at any object to instantly target it using advanced computer vision."
        />
        <FeatureCard 
          icon={<Activity size={32} color="var(--violet)" />}
          title="EEG Confirmation"
          description="Clench your jaw to confirm actions or trigger an emergency stop."
        />
        <FeatureCard 
          icon={<ShieldCheck size={32} color="var(--green)" />}
          title="Safe Autonomy"
          description="The robot handles the complex motion planning while you stay in control."
        />
      </div>
      
      <div style={{ position: 'absolute', bottom: '2rem', color: 'var(--text-secondary)', fontSize: '0.8rem', opacity: 0.5 }}>
        © 2026 Wall-eVN · All Systems Nominal
      </div>
    </div>
  );
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="card" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', gap: '1rem', alignItems: 'flex-start' }}>
      <div style={{ padding: '12px', background: 'rgba(255,255,255,0.05)', borderRadius: '12px' }}>
        {icon}
      </div>
      <h3 style={{ margin: 0, fontSize: '1.25rem' }}>{title}</h3>
      <p style={{ margin: 0, color: 'var(--text-secondary)', lineHeight: 1.5 }}>{description}</p>
    </div>
  );
}
