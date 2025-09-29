import React, { useState, useRef, useEffect } from 'react';
import * as THREE from 'three';

// IK (Inverse Kinematics) 헬퍼
class IKSolver {
  constructor(bones) {
    this.bones = bones;
    this.constraints = new Map();
  }

  addConstraint(boneName, constraint) {
    this.constraints.set(boneName, constraint);
  }

  solve(targetBone, targetPosition) {
    // 간단한 IK 체인 해결
    const chain = this.getChainToBone(targetBone);
    this.solveCCD(chain, targetPosition);
  }

  getChainToBone(targetBone) {
    const chain = [];
    let current = targetBone;
    
    while (current && current.parent) {
      chain.unshift(current);
      current = current.parent;
      
      // 최대 체인 길이 제한 (성능을 위해)
      if (chain.length > 5) break;
    }
    
    return chain;
  }

  solveCCD(chain, targetPosition) {
    const iterations = 10;
    const tolerance = 0.01;

    for (let i = 0; i < iterations; i++) {
      for (let j = chain.length - 2; j >= 0; j--) {
        const bone = chain[j];
        const endEffector = chain[chain.length - 1];
        
        const currentPos = new THREE.Vector3();
        endEffector.getWorldPosition(currentPos);
        
        const bonePos = new THREE.Vector3();
        bone.getWorldPosition(bonePos);
        
        const toEnd = currentPos.clone().sub(bonePos).normalize();
        const toTarget = targetPosition.clone().sub(bonePos).normalize();
        
        const angle = toEnd.angleTo(toTarget);
        
        if (angle < tolerance) continue;
        
        const axis = toEnd.clone().cross(toTarget).normalize();
        const quaternion = new THREE.Quaternion().setFromAxisAngle(axis, angle);
        
        bone.quaternion.multiplyQuaternions(quaternion, bone.quaternion);
      }
      
      // 수렴 체크
      const currentPos = new THREE.Vector3();
      chain[chain.length - 1].getWorldPosition(currentPos);
      
      if (currentPos.distanceTo(targetPosition) < tolerance) {
        break;
      }
    }
  }
}

// 포즈 에디터 컴포넌트
function PoseEditor({ skeleton, selectedBone, onBoneUpdate }) {
  const [ikMode, setIkMode] = useState(false);
  const [ikSolver, setIkSolver] = useState(null);
  const [boneRotation, setBoneRotation] = useState({ x: 0, y: 0, z: 0 });

  useEffect(() => {
    if (skeleton) {
      const solver = new IKSolver(skeleton.bones);
      setIkSolver(solver);
    }
  }, [skeleton]);

  useEffect(() => {
    if (selectedBone) {
      const rotation = selectedBone.rotation;
      setBoneRotation({
        x: rotation.x,
        y: rotation.y,
        z: rotation.z
      });
    }
  }, [selectedBone]);

  const handleRotationChange = (axis, value) => {
    if (!selectedBone) return;

    const newRotation = { ...boneRotation, [axis]: value };
    setBoneRotation(newRotation);
    
    selectedBone.rotation[axis] = value;
    
    if (onBoneUpdate) {
      onBoneUpdate(selectedBone);
    }
  };

  const resetBonePose = () => {
    if (!selectedBone) return;
    
    selectedBone.rotation.set(0, 0, 0);
    setBoneRotation({ x: 0, y: 0, z: 0 });
    
    if (onBoneUpdate) {
      onBoneUpdate(selectedBone);
    }
  };

  if (!selectedBone) {
    return (
      <div style={{ padding: '10px', color: '#666' }}>
        본을 선택하세요
      </div>
    );
  }

  return (
    <div style={{ padding: '10px' }}>
      <h4 style={{ margin: '0 0 10px 0' }}>
        포즈 편집: {selectedBone.name || 'Unnamed Bone'}
      </h4>

      <div style={{ marginBottom: '15px' }}>
        <label style={{ display: 'flex', alignItems: 'center' }}>
          <input
            type="checkbox"
            checked={ikMode}
            onChange={(e) => setIkMode(e.target.checked)}
            style={{ marginRight: '8px' }}
          />
          IK 모드
        </label>
      </div>

      <div style={{ marginBottom: '10px' }}>
        <label style={{ fontSize: '12px', fontWeight: 'bold' }}>
          X 회전: {(boneRotation.x * 180 / Math.PI).toFixed(1)}°
        </label>
        <input
          type="range"
          min={-Math.PI}
          max={Math.PI}
          step={0.01}
          value={boneRotation.x}
          onChange={(e) => handleRotationChange('x', parseFloat(e.target.value))}
          style={{ width: '100%', marginTop: '5px' }}
        />
      </div>

      <div style={{ marginBottom: '10px' }}>
        <label style={{ fontSize: '12px', fontWeight: 'bold' }}>
          Y 회전: {(boneRotation.y * 180 / Math.PI).toFixed(1)}°
        </label>
        <input
          type="range"
          min={-Math.PI}
          max={Math.PI}
          step={0.01}
          value={boneRotation.y}
          onChange={(e) => handleRotationChange('y', parseFloat(e.target.value))}
          style={{ width: '100%', marginTop: '5px' }}
        />
      </div>

      <div style={{ marginBottom: '15px' }}>
        <label style={{ fontSize: '12px', fontWeight: 'bold' }}>
          Z 회전: {(boneRotation.z * 180 / Math.PI).toFixed(1)}°
        </label>
        <input
          type="range"
          min={-Math.PI}
          max={Math.PI}
          step={0.01}
          value={boneRotation.z}
          onChange={(e) => handleRotationChange('z', parseFloat(e.target.value))}
          style={{ width: '100%', marginTop: '5px' }}
        />
      </div>

      <button
        onClick={resetBonePose}
        style={{
          padding: '8px 12px',
          backgroundColor: '#dc3545',
          color: 'white',
          border: 'none',
          borderRadius: '4px',
          cursor: 'pointer',
          width: '100%'
        }}
      >
        본 포즈 초기화
      </button>
    </div>
  );
}

export default PoseEditor;