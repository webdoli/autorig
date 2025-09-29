import React, { Suspense } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Stage, useGLTF } from '@react-three/drei';

// 3D 모델 컴포넌트
function Model({ url }) {
  try {
    const { scene } = useGLTF(url);
    return <primitive object={scene} />;
  } catch (error) {
    console.error('Model loading error:', error);
    return (
      <mesh>
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial color="gray" />
      </mesh>
    );
  }
}

// 로딩 컴포넌트
function LoadingSpinner() {
  return (
    <mesh>
      <sphereGeometry args={[0.5, 32, 32]} />
      <meshStandardMaterial color="blue" wireframe />
    </mesh>
  );
}

// 3D 캐릭터 뷰어 컴포넌트
function CharacterViewer({ modelUrl }) {
  return (
    <div style={{ width: '100%', height: '400px', border: '1px solid #ccc', borderRadius: '8px' }}>
      <Canvas camera={{ position: [0, 0, 5], fov: 50 }}>
        <Suspense fallback={<LoadingSpinner />}>
          <Stage adjustCamera intensity={0.5}>
            <Model url={modelUrl} />
          </Stage>
          <OrbitControls 
            enablePan={true} 
            enableZoom={true} 
            enableRotate={true}
            maxPolarAngle={Math.PI}
            minPolarAngle={0}
          />
        </Suspense>
        <ambientLight intensity={0.3} />
        <directionalLight position={[10, 10, 5]} intensity={1} />
      </Canvas>
    </div>
  );
}

export default CharacterViewer;