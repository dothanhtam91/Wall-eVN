import { useState } from 'react';
import { Wifi, WifiOff, Activity, CheckCircle, Brain, ArrowRight, Eye, Camera } from 'lucide-react';

interface SetupPageProps {
  onComplete: () => void;
}

export default function SetupPage({ onComplete }: SetupPageProps) {
  const [step, setStep] = useState<1 | 2 | 3 | 4>(1);
  const [robotConnected, setRobotConnected] = useState(false);
  const [museConnectionStatus, setMuseConnectionStatus] = useState<'idle' | 'connecting' | 'connected' | 'failed'>('idle');
  const [museError, setMuseError] = useState<string | null>(null);
  const [eyeTrackingCalibrated, setEyeTrackingCalibrated] = useState(false);
  const [trainingProgress, setTrainingProgress] = useState(0); // 0-100
  const [isTraining, setIsTraining] = useState(false);

  // No simulation: user connects robot via USB to Mac, then confirms
  const connectRobot = () => setRobotConnected(true);

  const connectMuse = async () => {
    setMuseConnectionStatus('connecting');
    setMuseError(null);
    try {
      const res = await fetch('/api/eeg/connect', { method: 'POST' });
      const data = await res.json().catch(() => ({}));
      if (data.connected) {
        setMuseConnectionStatus('connected');
      } else {
        setMuseConnectionStatus('failed');
        const err = data.error || data.detail?.[0]?.msg || (Array.isArray(data.detail) ? data.detail[0]?.msg : data.detail) || 'Connection failed';
        setMuseError(typeof err === 'string' ? err : 'Connection failed');
      }
    } catch {
      setMuseConnectionStatus('failed');
      setMuseError('Cannot reach backend');
    }
  };

  // No simulation: user verifies eye tracking, then proceeds
  const confirmEyeTracking = () => setEyeTrackingCalibrated(true);

  const startTraining = () => {
    setIsTraining(true);
    setTrainingProgress(0);
  };

  const handleClenchCalibration = () => {
    setTrainingProgress(prev => {
      const next = prev + 50;
      if (next >= 100) setIsTraining(false);
      return next >= 100 ? 100 : next;
    });
  };

  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      alignItems: 'center', 
      justifyContent: 'center', 
      minHeight: '100vh',
      padding: '2rem',
      maxWidth: '600px',
      margin: '0 auto'
    }}>
      <h1 className="gradient-text" style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>System Setup</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '3rem' }}>Complete these steps to initialize the Wall-eVN interface.</p>

      <div className="card" style={{ width: '100%', padding: '2rem', position: 'relative', overflow: 'hidden' }}>
        {/* Progress Bar */}
        <div style={{ 
          position: 'absolute', 
          top: 0, 
          left: 0, 
          height: '4px', 
          background: 'var(--card-border)', 
          width: '100%' 
        }}>
          <div style={{ 
            height: '100%', 
            background: 'var(--cyan)', 
            width: `${((step - 1) / 4) * 100}%`,
            transition: 'width 0.5s ease'
          }} />
        </div>

        {/* Step 1: Robot Connection */}
        {step === 1 && (
          <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' }}>
              <div style={{ 
                background: 'rgba(6, 182, 212, 0.1)', 
                padding: '12px', 
                borderRadius: '12px',
                color: 'var(--cyan)'
              }}>
                <Wifi size={32} />
              </div>
              <div>
                <h2 style={{ margin: 0, fontSize: '1.25rem' }}>Connect Robot</h2>
                <p style={{ margin: '4px 0 0 0', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Connect the robotic arm via USB to your Mac.</p>
              </div>
            </div>

            <div style={{ 
              background: 'rgba(0,0,0,0.2)', 
              borderRadius: '12px', 
              padding: '2rem', 
              textAlign: 'center',
              marginBottom: '2rem',
              border: '1px solid var(--card-border)'
            }}>
              {robotConnected ? (
                <div style={{ color: 'var(--green)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
                  <CheckCircle size={48} />
                  <span style={{ fontWeight: 600, fontSize: '1.1rem' }}>Connection Established</span>
                </div>
              ) : (
                <div style={{ color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
                  <WifiOff size={48} style={{ opacity: 0.5 }} />
                  <span>Connect robot via USB to your Mac</span>
                </div>
              )}
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1rem' }}>
              {!robotConnected ? (
                <button 
                  onClick={connectRobot}
                  style={{
                    background: 'var(--cyan)',
                    color: 'white',
                    border: 'none',
                    padding: '12px 24px',
                    borderRadius: '8px',
                    fontWeight: 600,
                    cursor: 'pointer'
                  }}
                >
                  I&apos;ve Connected Robot
                </button>
              ) : (
                <button 
                  onClick={() => setStep(2)}
                  style={{
                    background: 'var(--violet)',
                    color: 'white',
                    border: 'none',
                    padding: '12px 24px',
                    borderRadius: '8px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px'
                  }}
                >
                  Next Step <ArrowRight size={18} />
                </button>
              )}
            </div>
          </div>
        )}

        {/* Step 2: Eye Tracking Verification */}
        {step === 2 && (
          <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' }}>
              <div style={{ 
                background: 'rgba(244, 63, 94, 0.1)', 
                padding: '12px', 
                borderRadius: '12px',
                color: 'var(--rose)'
              }}>
                <Eye size={32} />
              </div>
              <div>
                <h2 style={{ margin: 0, fontSize: '1.25rem' }}>Verify Eye Tracking</h2>
                <p style={{ margin: '4px 0 0 0', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                  Eye movements help detect position to pick object.
                </p>
              </div>
            </div>

            <div style={{ 
              background: 'rgba(0,0,0,0.2)', 
              borderRadius: '12px', 
              padding: '2rem', 
              textAlign: 'center',
              marginBottom: '2rem',
              border: '1px solid var(--card-border)',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: '1.5rem'
            }}>
              <div style={{ 
                width: '100%', 
                aspectRatio: '16/9', 
                background: '#000', 
                borderRadius: '8px', 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                position: 'relative',
                overflow: 'hidden'
              }}>
                {/* Mock Face Tracking Overlay */}
                <div style={{
                  position: 'absolute',
                  width: '120px',
                  height: '160px',
                  border: '2px solid var(--cyan)',
                  borderRadius: '50%',
                  boxShadow: '0 0 20px rgba(6, 182, 212, 0.3)',
                  animation: 'pulse 2s infinite'
                }} />
                <div style={{
                  position: 'absolute',
                  top: '40%',
                  left: '35%',
                  width: '10px',
                  height: '10px',
                  background: 'var(--green)',
                  borderRadius: '50%'
                }} />
                <div style={{
                  position: 'absolute',
                  top: '40%',
                  right: '35%',
                  width: '10px',
                  height: '10px',
                  background: 'var(--green)',
                  borderRadius: '50%'
                }} />
                <Camera size={24} style={{ opacity: 0.5 }} />
              </div>
              
              <div style={{ color: eyeTrackingCalibrated ? 'var(--green)' : 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                {eyeTrackingCalibrated ? <CheckCircle size={20} /> : null}
                <span>{eyeTrackingCalibrated ? 'Eye tracking verified' : 'Verify gaze detection when ready'}</span>
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1rem' }}>
              {!eyeTrackingCalibrated && (
                <button 
                  onClick={confirmEyeTracking}
                  style={{
                    background: 'var(--cyan)',
                    color: 'white',
                    border: 'none',
                    padding: '12px 24px',
                    borderRadius: '8px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  I&apos;ve Verified
                </button>
              )}
              <button 
                onClick={() => setStep(3)}
                disabled={!eyeTrackingCalibrated}
                style={{
                  background: eyeTrackingCalibrated ? 'var(--violet)' : 'rgba(255,255,255,0.1)',
                  color: eyeTrackingCalibrated ? 'white' : 'rgba(255,255,255,0.3)',
                  border: 'none',
                  padding: '12px 24px',
                  borderRadius: '8px',
                  fontWeight: 600,
                  cursor: eyeTrackingCalibrated ? 'pointer' : 'not-allowed',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  transition: 'all 0.2s'
                }}
              >
                Next Step <ArrowRight size={18} />
              </button>
            </div>
          </div>
        )}

        {/* Step 3: Connect MUSE 2 */}
        {step === 3 && (
          <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' }}>
              <div style={{ 
                background: 'rgba(139, 92, 246, 0.1)', 
                padding: '12px', 
                borderRadius: '12px',
                color: 'var(--violet)'
              }}>
                <Activity size={32} />
              </div>
              <div>
                <h2 style={{ margin: 0, fontSize: '1.25rem' }}>Connect Headset</h2>
                <p style={{ margin: '4px 0 0 0', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Connect to MUSE 2. If muselsl is not in your venv, run <code style={{ background: 'rgba(0,0,0,0.3)', padding: '2px 6px', borderRadius: 4 }}>muselsl stream</code> in a terminal first (see docs/MUSE2_SETUP.md), then click Connect.</p>
              </div>
            </div>

            <div style={{ 
              background: 'rgba(0,0,0,0.2)', 
              borderRadius: '12px', 
              padding: '2rem', 
              textAlign: 'center',
              marginBottom: '2rem',
              border: '1px solid var(--card-border)',
              minHeight: '200px',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              {museConnectionStatus === 'connecting' && (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
                  <div className="spinner" style={{ width: '40px', height: '40px', borderTopColor: 'var(--violet)' }} />
                  <span style={{ color: 'var(--text-secondary)' }}>Searching for MUSE 2...</span>
                  <span style={{ fontSize: '0.85rem', opacity: 0.8 }}>Ensure headset is on and Bluetooth is enabled</span>
                </div>
              )}

              {(museConnectionStatus === 'idle' || museConnectionStatus === 'failed') && (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
                  {museConnectionStatus === 'failed' && museError && (
                    <span style={{ color: 'var(--rose)', fontSize: '0.9rem', textAlign: 'center' }}>{museError}</span>
                  )}
                  {museConnectionStatus === 'failed' && (
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', textAlign: 'center', maxWidth: 380 }}>
                      Open a new terminal and run <code style={{ background: 'rgba(0,0,0,0.3)', padding: '2px 6px', borderRadius: 4 }}>muselsl stream</code> (install via conda if pip fails), then click Retry.
                    </span>
                  )}
                  <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', justifyContent: 'center' }}>
                  <button 
                  onClick={connectMuse}
                  style={{
                    background: 'var(--violet)',
                    color: 'white',
                    border: 'none',
                    padding: '16px 32px',
                    borderRadius: '12px',
                    fontSize: '1.1rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                    boxShadow: '0 0 20px rgba(139, 92, 246, 0.3)',
                    transition: 'transform 0.2s'
                  }}
                  onMouseOver={(e) => e.currentTarget.style.transform = 'scale(1.05)'}
                  onMouseOut={(e) => e.currentTarget.style.transform = 'scale(1)'}
                >
                  {museConnectionStatus === 'failed' ? 'Retry' : 'Connect'}
                </button>
                  </div>
                </div>
              )}

              {museConnectionStatus === 'connected' && (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem', color: 'var(--green)' }}>
                  <div style={{ background: 'rgba(16, 185, 129, 0.1)', padding: '16px', borderRadius: '50%' }}>
                    <CheckCircle size={48} />
                  </div>
                  <span style={{ fontSize: '1.2rem', fontWeight: 600 }}>Connected — signal will stream on the dashboard</span>
                </div>
              )}

            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
              <div />
              <button 
                onClick={() => setStep(4)}
                disabled={museConnectionStatus !== 'connected'}
                style={{
                  background: museConnectionStatus === 'connected' ? 'var(--violet)' : 'rgba(255,255,255,0.1)',
                  color: museConnectionStatus === 'connected' ? 'white' : 'rgba(255,255,255,0.3)',
                  border: 'none',
                  padding: '12px 24px',
                  borderRadius: '8px',
                  fontWeight: 600,
                  cursor: museConnectionStatus === 'connected' ? 'pointer' : 'not-allowed',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  transition: 'all 0.2s'
                }}
              >
                Next Step <ArrowRight size={18} />
              </button>
            </div>
          </div>
        )}

        {/* Step 4: Command Calibration */}
        {step === 4 && (
          <div className="animate-fade-in">
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem' }}>
              <div style={{ 
                background: 'rgba(16, 185, 129, 0.1)', 
                padding: '12px', 
                borderRadius: '12px',
                color: 'var(--green)'
              }}>
                <Brain size={32} />
              </div>
              <div>
                <h2 style={{ margin: 0, fontSize: '1.25rem' }}>Command Calibration</h2>
                <p style={{ margin: '4px 0 0 0', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                  <strong>Clench</strong> to CONFIRM or STOP.
                </p>
              </div>
            </div>

            <div style={{ 
              background: 'rgba(0,0,0,0.2)', 
              borderRadius: '12px', 
              padding: '2rem', 
              textAlign: 'center',
              marginBottom: '2rem',
              border: '1px solid var(--card-border)'
            }}>
              {!isTraining && trainingProgress === 0 && (
                <>
                  <p style={{ fontSize: '1.1rem', marginBottom: '1.5rem' }}>
                    Follow the prompts to train your <strong>Clench</strong> command.
                  </p>
                  <button 
                    onClick={startTraining}
                    style={{
                      background: 'var(--cyan)',
                      color: 'white',
                      border: 'none',
                      padding: '12px 32px',
                      borderRadius: '8px',
                      fontWeight: 600,
                      cursor: 'pointer',
                      fontSize: '1rem'
                    }}
                  >
                    Start Calibration
                  </button>
                </>
              )}

              {isTraining && (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1.5rem' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                    {trainingProgress < 50 ? "CLENCH 1" : "CLENCH 2"}
                  </div>
                  
                  <button
                    onClick={handleClenchCalibration}
                    style={{
                      width: '120px',
                      height: '120px',
                      borderRadius: '50%',
                      background: 'var(--rose)',
                      border: '4px solid rgba(255,255,255,0.2)',
                      color: 'white',
                      fontSize: '1.2rem',
                      fontWeight: 700,
                      cursor: 'pointer',
                      boxShadow: '0 0 30px rgba(244, 63, 94, 0.4)',
                      transition: 'transform 0.1s',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '4px'
                    }}
                    onMouseDown={(e) => e.currentTarget.style.transform = 'scale(0.95)'}
                    onMouseUp={(e) => e.currentTarget.style.transform = 'scale(1)'}
                  >
                    <Activity size={32} />
                    <span>CLENCH</span>
                  </button>
                  
                  <div style={{ width: '100%' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem', fontSize: '0.9rem' }}>
                      <span>Calibration Progress</span>
                      <span>{trainingProgress}%</span>
                    </div>
                    <div style={{ height: '8px', background: 'rgba(255,255,255,0.1)', borderRadius: '4px', overflow: 'hidden' }}>
                      <div style={{ 
                        height: '100%', 
                        width: `${trainingProgress}%`, 
                        background: 'var(--rose)',
                        transition: 'width 0.3s cubic-bezier(0.34, 1.56, 0.64, 1)'
                      }} />
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '8px', fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                      <span style={{ opacity: trainingProgress >= 50 ? 1 : 0.3 }}>✓ Clench 1 Recorded</span>
                      <span style={{ opacity: trainingProgress === 100 ? 1 : 0.3 }}>✓ Clench 2 Recorded</span>
                    </div>
                  </div>
                </div>
              )}

              {trainingProgress === 100 && (
                <div style={{ color: 'var(--green)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
                  <CheckCircle size={48} />
                  <span style={{ fontWeight: 600, fontSize: '1.1rem' }}>Calibration Complete</span>
                </div>
              )}
            </div>

            {trainingProgress === 100 && (
              <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                <button 
                  onClick={onComplete}
                  style={{
                    background: 'var(--green)',
                    color: 'white',
                    border: 'none',
                    padding: '12px 24px',
                    borderRadius: '8px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    boxShadow: '0 0 20px rgba(16, 185, 129, 0.3)'
                  }}
                >
                  Launch Interface <ArrowRight size={18} />
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
