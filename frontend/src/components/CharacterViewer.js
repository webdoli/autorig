import React, { useState, useRef, useEffect, Suspense } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { 
  OrbitControls, 
  useGLTF, 
  Stage, 
  ContactShadows, 
  Environment,
  TransformControls,
  Html
} from '@react-three/drei';
import * as THREE from 'three';
import PoseEditor from './PoseEditor';
import AnimationController from './AnimationController';

// 본 헬퍼 컴포넌트
function BoneHelper({ skeleton, visible }) {
  const helperRef = useRef();
  
  useEffect(() => {
    if (skeleton && visible) {
      const helper = new THREE.SkeletonHelper(skeleton.bones[0].parent);
      helper.material.linewidth = 3;
      helperRef.current = helper;
      return () => {
        if (helper) {
          helper.dispose();
        }
      };
    }
  }, [skeleton, visible]);

  if (!skeleton || !visible || !helperRef.current) return null;
  
  return <primitive object={helperRef.current} />;
}

// 3D 모델 컴포넌트 (포즈 조작 기능 포함)
function EditableModel({ 
  url, 
  poseMode, 
  selectedBone, 
  onBoneSelect,
  onSkeletonReady,
  onAnimationsReady,
  onMixerReady
}) {
  const modelRef = useRef();
  const mixerRef = useRef();
  const [skeleton, setSkeleton] = useState(null);
  const [bones, setBones] = useState([]);
  
  // 캐시 버스팅을 위한 timestamp 추가
  const cacheKey = `${url}?t=${Date.now()}`;
  
  // useGLTF를 Suspense 경계 안에서 안전하게 사용
  const { scene, animations } = useGLTF(cacheKey);

  useFrame((state, delta) => {
    if (mixerRef.current) {
      mixerRef.current.update(delta);
    }
  });

  useEffect(() => {
    if (scene) {
      console.log('GLB 로딩 성공:', scene);
      const model = scene.clone();
      
      // 스켈레톤 찾기
      model.traverse((child) => {
        console.log('Child found:', child.name, child.type);
        if (child.isSkinnedMesh && child.skeleton) {
          console.log('Skeleton found:', child.skeleton);
          setSkeleton(child.skeleton);
          setBones(child.skeleton.bones);
          
          // 부모 컴포넌트에 스켈레톤 전달
          if (onSkeletonReady) {
            onSkeletonReady(child.skeleton);
          }
        }
      });

      // 애니메이션 설정
      if (animations && animations.length > 0) {
        console.log('Animations found:', animations.length);
        mixerRef.current = new THREE.AnimationMixer(model);
        
        // 부모 컴포넌트에 애니메이션과 믹서 전달
        if (onAnimationsReady) {
          onAnimationsReady(animations);
        }
        if (onMixerReady) {
          onMixerReady(mixerRef.current);
        }

        // 첫 번째 애니메이션 재생 (있다면)
        if (animations[0]) {
          const action = mixerRef.current.clipAction(animations[0]);
          action.play();
        }
      } else {
        console.log('No animations found');
      }

      modelRef.current = model;
    }
  }, [scene, animations, onSkeletonReady, onAnimationsReady, onMixerReady]);

  const handleBoneClick = (bone, event) => {
    event.stopPropagation();
    if (poseMode && onBoneSelect) {
      onBoneSelect(bone);
    }
  };

  if (!scene) {
    console.log('Scene is not loaded yet');
    return null;
  }

  return (
    <group>
      {modelRef.current && <primitive object={modelRef.current} />}
      
      {/* 스켈레톤 헬퍼 */}
      {poseMode && skeleton && (
        <BoneHelper skeleton={skeleton} visible={poseMode} />
      )}
      
      {/* 선택 가능한 본들 */}
      {poseMode && bones.map((bone, index) => (
        <mesh
          key={`bone-${index}`}
          position={bone.position}
          onClick={(e) => handleBoneClick(bone, e)}
          visible={false}
        >
          <sphereGeometry args={[0.02]} />
          <meshBasicMaterial color="red" />
        </mesh>
      ))}
      
      {/* 선택된 본의 Transform Controls */}
      {selectedBone && poseMode && (
        <TransformControls object={selectedBone} mode="rotate" showX showY showZ />
      )}
    </group>
  );
}

// 오류 경계 컴포넌트
class GLBErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('GLB loading error caught by boundary:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <Html center>
          <div style={{
            color: 'white',
            background: 'rgba(255, 87, 34, 0.9)',
            padding: '20px',
            borderRadius: '8px',
            textAlign: 'center',
            maxWidth: '300px',
            boxShadow: '0 4px 20px rgba(0,0,0,0.3)'
          }}>
            <div style={{ fontSize: '24px', marginBottom: '10px' }}>⚠️</div>
            <div style={{ fontWeight: 'bold', marginBottom: '10px' }}>3D 모델 로딩 실패</div>
            <div style={{ fontSize: '12px', color: '#fff', opacity: 0.8, lineHeight: 1.4 }}>
              GLB 파일 형식이 올바르지 않거나<br/>
              네트워크 문제가 발생했습니다.<br/>
              <br/>
              <strong>해결 방법:</strong><br/>
              1. 새로운 이미지로 다시 생성해보세요<br/>
              2. 페이지를 새로고침 해보세요
            </div>
            <button
              onClick={() => window.location.reload()}
              style={{
                marginTop: '15px',
                padding: '8px 16px',
                background: 'white',
                color: '#ff5722',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                fontWeight: 'bold'
              }}
            >
              페이지 새로고침
            </button>
          </div>
        </Html>
      );
    }

    return this.props.children;
  }
}

// 로딩 컴포넌트
function LoadingSpinner() {
  return (
    <Html center>
      <div style={{ 
        color: 'white', 
        fontSize: '18px', 
        textAlign: 'center',
        background: 'rgba(102, 126, 234, 0.9)',
        padding: '25px 35px',
        borderRadius: '12px',
        boxShadow: '0 8px 32px rgba(0,0,0,0.3)',
        backdropFilter: 'blur(10px)',
        border: '1px solid rgba(255,255,255,0.1)'
      }}>
        <div style={{ 
          animation: 'spin 1s linear infinite',
          fontSize: '24px', 
          marginBottom: '15px' 
        }}>
          🔄
        </div>
        <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>
          3D 모델 로딩 중...
        </div>
        <div style={{ 
          fontSize: '12px', 
          opacity: 0.8,
          animation: 'pulse 2s ease-in-out infinite alternate'
        }}>
          GLB 파일을 처리하고 있습니다
        </div>
      </div>
      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        @keyframes pulse {
          from { opacity: 0.6; }
          to { opacity: 1; }
        }
      `}</style>
    </Html>
  );
}

// 제어 패널
function ControlPanel({ 
  poseMode, 
  setPoseMode, 
  selectedBone, 
  skeleton,
  animations,
  mixer,
  onResetPose, 
  onExportModel,
  onBoneUpdate,
  onAnimationChange,
  modelUrl 
}) {
  const [activeTab, setActiveTab] = useState('tools');

  return (
    <div style={{
      position: 'absolute',
      top: '10px',
      right: '10px',
      background: 'rgba(255, 255, 255, 0.95)',
      borderRadius: '8px',
      boxShadow: '0 4px 20px rgba(0,0,0,0.15)',
      minWidth: '280px',
      maxHeight: '80vh',
      overflow: 'hidden',
      zIndex: 1000
    }}>
      {/* 탭 헤더 */}
      <div style={{
        display: 'flex',
        borderBottom: '1px solid #ddd'
      }}>
        {[
          { id: 'tools', label: '🛠️ 도구' },
          { id: 'pose', label: '🎭 포즈' },
          { id: 'anim', label: '🎬 애니메이션' }
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              flex: 1,
              padding: '12px 8px',
              border: 'none',
              background: activeTab === tab.id ? '#007bff' : 'transparent',
              color: activeTab === tab.id ? 'white' : '#666',
              cursor: 'pointer',
              fontSize: '12px',
              fontWeight: activeTab === tab.id ? 'bold' : 'normal'
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* 탭 내용 */}
      <div style={{ maxHeight: 'calc(80vh - 50px)', overflowY: 'auto' }}>
        {activeTab === 'tools' && (
          <div style={{ padding: '15px' }}>
            <h4 style={{ margin: '0 0 10px 0' }}>3D 에디터 도구</h4>
            
            <div style={{ marginBottom: '10px' }}>
              <label style={{ display: 'flex', alignItems: 'center' }}>
                <input
                  type="checkbox"
                  checked={poseMode}
                  onChange={(e) => setPoseMode(e.target.checked)}
                  style={{ marginRight: '8px' }}
                />
                포즈 편집 모드
              </label>
            </div>

            {selectedBone && (
              <div style={{ marginBottom: '10px', fontSize: '12px', color: '#666' }}>
                선택된 본: {selectedBone.name || 'Unnamed'}
              </div>
            )}

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <button
                onClick={onResetPose}
                style={{
                  padding: '10px 12px',
                  backgroundColor: '#ffc107',
                  color: 'black',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                🔄 전체 포즈 초기화
              </button>
              
              <button
                onClick={onExportModel}
                style={{
                  padding: '10px 12px',
                  backgroundColor: '#28a745',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                💾 현재 포즈 내보내기
              </button>

              <a 
                href={modelUrl} 
                download
                style={{
                  padding: '10px 12px',
                  backgroundColor: '#007bff',
                  color: 'white',
                  textDecoration: 'none',
                  borderRadius: '4px',
                  textAlign: 'center',
                  fontSize: '14px',
                  fontWeight: 'bold'
                }}
              >
                📥 원본 GLB 다운로드
              </a>
            </div>
          </div>
        )}

        {activeTab === 'pose' && (
          <PoseEditor
            skeleton={skeleton}
            selectedBone={selectedBone}
            onBoneUpdate={onBoneUpdate}
          />
        )}

        {activeTab === 'anim' && (
          <AnimationController
            animations={animations}
            mixer={mixer}
            onAnimationChange={onAnimationChange}
          />
        )}
      </div>
    </div>
  );
}

// 메인 3D 캐릭터 뷰어 컴포넌트
function CharacterViewer({ modelUrl }) {
  const [poseMode, setPoseMode] = useState(false);
  const [selectedBone, setSelectedBone] = useState(null);
  const [skeleton, setSkeleton] = useState(null);
  const [animations, setAnimations] = useState([]);
  const [mixer, setMixer] = useState(null);
  const [cameraPosition, setCameraPosition] = useState([0, 1.5, 3]);

  if (!modelUrl) {
    return (
      <div style={{ 
        width: '100%', 
        height: '600px', 
        border: '2px dashed #ccc', 
        borderRadius: '8px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: '#f9f9f9',
        flexDirection: 'column',
        gap: '10px'
      }}>
        <div style={{ fontSize: '24px', color: '#666' }}>🎭</div>
        <p style={{ color: '#666', textAlign: 'center' }}>
          3D 모델이 준비되면 여기에 표시됩니다
        </p>
      </div>
    );
  }

  const handleResetPose = () => {
    if (skeleton) {
      skeleton.bones.forEach(bone => {
        bone.rotation.set(0, 0, 0);
      });
    }
    setSelectedBone(null);
    console.log('전체 포즈가 초기화되었습니다');
  };

  const handleExportModel = () => {
    // GLTFExporter를 사용하여 현재 포즈의 모델을 내보내기
    console.log('현재 포즈로 모델 내보내기');
    alert('모델 내보내기 기능은 곧 구현될 예정입니다');
  };

  const handleBoneUpdate = (bone) => {
    // 본이 업데이트될 때 호출
    console.log('본 업데이트:', bone.name);
  };

  const handleAnimationChange = (animation) => {
    console.log('애니메이션 변경:', animation.name);
  };

  return (
    <div style={{ 
      position: 'relative',
      width: '100%', 
      height: '600px', 
      border: '1px solid #ddd', 
      borderRadius: '8px',
      overflow: 'hidden',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
    }}>
      <Canvas 
        camera={{ position: cameraPosition, fov: 50 }}
        shadows
        gl={{ antialias: true, alpha: false }}
      >
        <Suspense fallback={<LoadingSpinner />}>
          {/* 환경 설정 */}
          <Environment preset="studio" />
          <ContactShadows 
            position={[0, -0.8, 0]} 
            opacity={0.25} 
            scale={10} 
            blur={1.5} 
            far={0.8} 
          />

          {/* 3D 모델 - ErrorBoundary로 감쌈 */}
          <GLBErrorBoundary>
            <EditableModel
              url={modelUrl}
              poseMode={poseMode}
              selectedBone={selectedBone}
              onBoneSelect={setSelectedBone}
              onSkeletonReady={setSkeleton}
              onAnimationsReady={setAnimations}
              onMixerReady={setMixer}
            />
          </GLBErrorBoundary>

          {/* 카메라 컨트롤 */}
          <OrbitControls
            enablePan={true}
            enableZoom={true}
            enableRotate={true}
            maxPolarAngle={Math.PI}
            minPolarAngle={0}
            target={[0, 1, 0]}
            maxDistance={10}
            minDistance={1}
          />

          {/* 조명 */}
          <ambientLight intensity={0.4} />
          <directionalLight 
            position={[10, 10, 5]} 
            intensity={1.2} 
            castShadow
            shadow-mapSize-width={2048}
            shadow-mapSize-height={2048}
          />
          <pointLight position={[-10, 0, -5]} intensity={0.5} />
          <spotLight 
            position={[0, 10, 0]} 
            angle={0.3} 
            penumbra={1} 
            intensity={0.8}
            castShadow
          />
        </Suspense>
      </Canvas>

      {/* 제어 패널 */}
      <ControlPanel
        poseMode={poseMode}
        setPoseMode={setPoseMode}
        selectedBone={selectedBone}
        skeleton={skeleton}
        animations={animations}
        mixer={mixer}
        onResetPose={handleResetPose}
        onExportModel={handleExportModel}
        onBoneUpdate={handleBoneUpdate}
        onAnimationChange={handleAnimationChange}
        modelUrl={modelUrl}
      />
    </div>
  );
}

export default CharacterViewer;