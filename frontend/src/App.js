import React, { useState, useCallback, useRef } from 'react';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';
import './App.css';
import CharacterViewer from './components/CharacterViewer';
import ProgressTracker from './components/ProgressTracker';

function App() {
  const [uploadedImage, setUploadedImage] = useState(null);
  const [taskId, setTaskId] = useState(null);
  const [taskStatus, setTaskStatus] = useState(null);
  const [characterModel, setCharacterModel] = useState(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const pollIntervalRef = useRef(null);

  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  // 파일 드롭존 설정
  const onDrop = useCallback((acceptedFiles) => {
    const file = acceptedFiles[0];
    if (file && file.type.startsWith('image/')) {
      setUploadedImage(file);
      setTaskStatus(null);
      setCharacterModel(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.webp']
    },
    multiple: false
  });

  // 3D 캐릭터 생성 시작
  const startGeneration = async () => {
    if (!uploadedImage) return;

    setIsGenerating(true);
    setTaskStatus(null);
    setCharacterModel(null);

    try {
      const formData = new FormData();
      formData.append('file', uploadedImage);

      const response = await axios.post(`${API_BASE_URL}/upload-face`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const newTaskId = response.data.task_id;
      setTaskId(newTaskId);
      
      // 작업 상태 폴링 시작
      startStatusPolling(newTaskId);

    } catch (error) {
      console.error('Upload failed:', error);
      setIsGenerating(false);
      alert('업로드 실패: ' + (error.response?.data?.detail || error.message));
    }
  };

  // 작업 상태 폴링
  const startStatusPolling = (taskId) => {
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current);
    }

    pollIntervalRef.current = setInterval(async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/task-status/${taskId}`);
        const status = response.data;
        
        setTaskStatus(status);

        if (status.status === 'completed') {
          clearInterval(pollIntervalRef.current);
          setIsGenerating(false);
          
          // 완성된 모델 다운로드 준비
          setCharacterModel({
            downloadUrl: `${API_BASE_URL}/download/${taskId}`,
            taskId: taskId
          });

        } else if (status.status === 'failed') {
          clearInterval(pollIntervalRef.current);
          setIsGenerating(false);
          alert('캐릭터 생성 실패: ' + status.message);
        }
      } catch (error) {
        console.error('Status polling failed:', error);
      }
    }, 2000); // 2초마다 상태 확인
  };

  // 컴포넌트 언마운트 시 폴링 정리
  React.useEffect(() => {
    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
      }
    };
  }, []);

  // 새로운 이미지 업로드
  const resetGeneration = () => {
    setUploadedImage(null);
    setTaskId(null);
    setTaskStatus(null);
    setCharacterModel(null);
    setIsGenerating(false);
    
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>AutoRig 3D Character Generator</h1>
        <p>얼굴 이미지를 업로드하여 3D 캐릭터를 생성하세요</p>
      </header>

      <main className="App-main">
        {/* 파일 업로드 영역 */}
        {!uploadedImage && (
          <div className="upload-section">
            <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
              <input {...getInputProps()} />
              {isDragActive ? (
                <p>이미지를 여기에 드롭하세요...</p>
              ) : (
                <div>
                  <p>얼굴 이미지를 드래그 앤 드롭하거나 클릭하여 선택하세요</p>
                  <p className="file-types">지원 형식: PNG, JPG, JPEG, WEBP</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* 업로드된 이미지 미리보기 */}
        {uploadedImage && !isGenerating && !characterModel && (
          <div className="preview-section">
            <h2>업로드된 이미지</h2>
            <div className="image-preview">
              <img 
                src={URL.createObjectURL(uploadedImage)} 
                alt="Uploaded face" 
                style={{ maxWidth: '300px', maxHeight: '300px', borderRadius: '8px' }}
              />
            </div>
            <div className="action-buttons">
              <button 
                onClick={startGeneration}
                className="generate-button"
                disabled={isGenerating}
              >
                3D 캐릭터 생성 시작
              </button>
              <button 
                onClick={resetGeneration}
                className="reset-button"
              >
                다른 이미지 선택
              </button>
            </div>
          </div>
        )}

        {/* 진행 상태 표시 */}
        {isGenerating && taskStatus && (
          <div className="progress-section">
            <ProgressTracker status={taskStatus} />
          </div>
        )}

        {/* 완성된 3D 캐릭터 */}
        {characterModel && (
          <div className="result-section">
            <h2>생성된 3D 캐릭터</h2>
            <CharacterViewer modelUrl={characterModel.downloadUrl} />
            <div className="result-actions">
              <a 
                href={characterModel.downloadUrl}
                download={`character_${characterModel.taskId}.glb`}
                className="download-button"
              >
                3D 모델 다운로드
              </a>
              <button 
                onClick={resetGeneration}
                className="new-character-button"
              >
                새 캐릭터 생성
              </button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;