import type { SystemStatus } from '../types';
import { Check, AlertCircle, Circle, Activity } from 'lucide-react';

interface PipelineProps {
  status: SystemStatus;
}

export default function Pipeline({ status }: PipelineProps) {
  const stages = [
    { id: 'brain', label: 'Brain' },
    { id: 'vision', label: 'Vision' },
    { id: 'planner', label: 'Planner' },
    { id: 'robot', label: 'Robot' },
  ];

  const getStageStatus = (stageId: string) => {
    const { pipeline = 'idle' } = status;
    
    if (pipeline === 'stopped') return 'error';
    if (pipeline === 'success') return 'success';
    if (pipeline === 'error' && (stageId === 'planner' || stageId === 'robot')) return 'error';
    
    if (pipeline === 'waiting') {
      if (stageId === 'brain' || stageId === 'vision') return 'active';
    }
    
    if (pipeline === 'active') {
      if (stageId === 'planner' || stageId === 'robot') return 'active';
      if (stageId === 'brain' || stageId === 'vision') return 'success'; // Previous stages done
    }
    
    return 'idle';
  };

  const renderIcon = (status: string) => {
    switch (status) {
      case 'success': return <Check size={16} />;
      case 'error': return <AlertCircle size={16} />;
      case 'active': return <Activity size={16} />;
      default: return <Circle size={16} />;
    }
  };

  return (
    <div className="card" style={{ padding: '2rem' }}>
      <h3 style={{ margin: '0 0 2rem 0', fontSize: '1rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-secondary)' }}>Pipeline Status</h3>
      <div className="pipeline-container">
        {stages.map((stage) => {
          const st = getStageStatus(stage.id);
          return (
            <div key={stage.id} className={`pipeline-node ${st}`}>
              {renderIcon(st)}
              <span className="pipeline-label">{stage.label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
