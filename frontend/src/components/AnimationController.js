import React, { useState, useEffect } from 'react';

// 애니메이션 컨트롤러 컴포넌트
function AnimationController({ animations, mixer, onAnimationChange }) {
  const [currentAnimation, setCurrentAnimation] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [animationSpeed, setAnimationSpeed] = useState(1);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);

  useEffect(() => {
    if (animations && animations.length > 0 && mixer) {
      const firstAnimation = animations[0];
      setCurrentAnimation(firstAnimation);
      setDuration(firstAnimation.duration);
      
      if (onAnimationChange) {
        onAnimationChange(firstAnimation);
      }
    }
  }, [animations, mixer, onAnimationChange]);

  const playAnimation = (animation) => {
    if (!mixer || !animation) return;

    // 모든 액션 중지
    mixer.stopAllAction();

    // 새 액션 시작
    const action = mixer.clipAction(animation);
    action.timeScale = animationSpeed;
    action.play();
    
    setIsPlaying(true);
    setCurrentAnimation(animation);
    setDuration(animation.duration);
  };

  const pauseAnimation = () => {
    if (!mixer) return;
    
    mixer.stopAllAction();
    setIsPlaying(false);
  };

  const handleSpeedChange = (speed) => {
    setAnimationSpeed(speed);
    
    if (mixer) {
      mixer._actions.forEach(action => {
        action.timeScale = speed;
      });
    }
  };

  const handleTimeSeek = (time) => {
    if (!mixer || !currentAnimation) return;
    
    setCurrentTime(time);
    
    mixer._actions.forEach(action => {
      if (action._clip === currentAnimation) {
        action.time = time;
      }
    });
  };

  if (!animations || animations.length === 0) {
    return (
      <div style={{ padding: '10px', color: '#666' }}>
        애니메이션이 없습니다
      </div>
    );
  }

  return (
    <div style={{ padding: '10px' }}>
      <h4 style={{ margin: '0 0 10px 0' }}>애니메이션 제어</h4>

      {/* 애니메이션 선택 */}
      <div style={{ marginBottom: '10px' }}>
        <label style={{ fontSize: '12px', fontWeight: 'bold', display: 'block', marginBottom: '5px' }}>
          애니메이션 선택:
        </label>
        <select
          value={currentAnimation?.name || ''}
          onChange={(e) => {
            const selected = animations.find(anim => anim.name === e.target.value);
            if (selected) playAnimation(selected);
          }}
          style={{ width: '100%', padding: '5px' }}
        >
          {animations.map((animation, index) => (
            <option key={index} value={animation.name}>
              {animation.name || `Animation ${index + 1}`}
            </option>
          ))}
        </select>
      </div>

      {/* 재생 컨트롤 */}
      <div style={{ marginBottom: '10px', display: 'flex', gap: '5px' }}>
        <button
          onClick={() => isPlaying ? pauseAnimation() : playAnimation(currentAnimation)}
          style={{
            padding: '8px 12px',
            backgroundColor: isPlaying ? '#dc3545' : '#28a745',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
            flex: 1
          }}
        >
          {isPlaying ? '⏸️ 일시정지' : '▶️ 재생'}
        </button>
        
        <button
          onClick={() => {
            pauseAnimation();
            handleTimeSeek(0);
          }}
          style={{
            padding: '8px 12px',
            backgroundColor: '#6c757d',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          ⏹️
        </button>
      </div>

      {/* 속도 조절 */}
      <div style={{ marginBottom: '10px' }}>
        <label style={{ fontSize: '12px', fontWeight: 'bold' }}>
          재생 속도: {animationSpeed.toFixed(1)}x
        </label>
        <input
          type="range"
          min={0.1}
          max={3}
          step={0.1}
          value={animationSpeed}
          onChange={(e) => handleSpeedChange(parseFloat(e.target.value))}
          style={{ width: '100%', marginTop: '5px' }}
        />
      </div>

      {/* 타임라인 */}
      <div style={{ marginBottom: '10px' }}>
        <label style={{ fontSize: '12px', fontWeight: 'bold' }}>
          시간: {currentTime.toFixed(2)}s / {duration.toFixed(2)}s
        </label>
        <input
          type="range"
          min={0}
          max={duration}
          step={0.01}
          value={currentTime}
          onChange={(e) => handleTimeSeek(parseFloat(e.target.value))}
          style={{ width: '100%', marginTop: '5px' }}
        />
      </div>

      {/* 애니메이션 정보 */}
      {currentAnimation && (
        <div style={{ fontSize: '11px', color: '#666', marginTop: '10px' }}>
          <div>이름: {currentAnimation.name || 'Unnamed'}</div>
          <div>길이: {duration.toFixed(2)}초</div>
          <div>트랙: {currentAnimation.tracks.length}개</div>
        </div>
      )}
    </div>
  );
}

export default AnimationController;