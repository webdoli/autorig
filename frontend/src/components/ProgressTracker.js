import React from 'react';

function ProgressTracker({ status }) {
  const getProgressColor = (progress) => {
    if (progress < 30) return '#ff6b6b';
    if (progress < 70) return '#ffa726';
    return '#4caf50';
  };

  const getStatusIcon = (statusType) => {
    switch (statusType) {
      case 'pending':
        return '⏳';
      case 'processing':
        return '⚙️';
      case 'completed':
        return '✅';
      case 'failed':
        return '❌';
      default:
        return '❓';
    }
  };

  return (
    <div className="progress-tracker">
      <div className="progress-header">
        <h3>
          {getStatusIcon(status.status)} 캐릭터 생성 중...
        </h3>
        <p className="status-message">{status.message}</p>
      </div>
      
      <div className="progress-bar-container">
        <div 
          className="progress-bar"
          style={{
            width: `${status.progress}%`,
            backgroundColor: getProgressColor(status.progress)
          }}
        >
          <span className="progress-text">{status.progress}%</span>
        </div>
      </div>

      <div className="progress-steps">
        <div className={`step ${status.progress >= 10 ? 'active' : ''} ${status.progress >= 50 ? 'completed' : ''}`}>
          <div className="step-icon">🎭</div>
          <div className="step-label">얼굴 분석</div>
        </div>
        
        <div className={`step ${status.progress >= 30 ? 'active' : ''} ${status.progress >= 70 ? 'completed' : ''}`}>
          <div className="step-icon">🎨</div>
          <div className="step-label">3D 모델 생성</div>
        </div>
        
        <div className={`step ${status.progress >= 50 ? 'active' : ''} ${status.progress >= 90 ? 'completed' : ''}`}>
          <div className="step-icon">🦴</div>
          <div className="step-label">자동 리깅</div>
        </div>
        
        <div className={`step ${status.progress >= 90 ? 'active' : ''} ${status.progress >= 100 ? 'completed' : ''}`}>
          <div className="step-icon">🎬</div>
          <div className="step-label">최적화</div>
        </div>
      </div>

      {status.status === 'processing' && (
        <div className="loading-animation">
          <div className="spinner"></div>
        </div>
      )}
    </div>
  );
}

export default ProgressTracker;