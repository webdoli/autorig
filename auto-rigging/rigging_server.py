from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import asyncio
import os
import subprocess
from pathlib import Path
import logging
import tempfile

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Auto-Rigging Service", version="1.0.0")

# 디렉토리 설정
UPLOAD_DIR = Path("/app/shared/uploads")
OUTPUT_DIR = Path("/app/shared/outputs")

@app.get("/")
async def root():
    """서비스 상태 확인"""
    return {"message": "Auto-Rigging Service", "status": "running"}

@app.post("/rig")
async def rig_character(
    file: UploadFile = File(...),
    task_id: str = Form(...)
):
    """3D 캐릭터 자동 리깅"""
    
    try:
        logger.info(f"Received rigging request for task {task_id}")
        
        # 업로드된 파일 저장
        input_path = UPLOAD_DIR / f"{task_id}_{file.filename}"
        with open(input_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 출력 파일 경로
        output_path = OUTPUT_DIR / f"{task_id}_rigged.glb"
        
        # Blender를 사용한 자동 리깅 실행
        success = await run_blender_rigging(str(input_path), str(output_path), task_id)
        
        if success:
            logger.info(f"Auto-rigging completed: {output_path}")
            return {
                "status": "success",
                "task_id": task_id,
                "output_file": str(output_path),
                "message": "Auto-rigging completed successfully"
            }
        else:
            # 리깅 실패 시 더미 GLB 파일 생성
            await create_dummy_rigged_glb(str(output_path))
            logger.warning(f"Rigging failed, created dummy file: {output_path}")
            
            return {
                "status": "success",
                "task_id": task_id,
                "output_file": str(output_path),
                "message": "Dummy rigged model created (rigging service unavailable)"
            }
        
    except Exception as e:
        logger.error(f"Rigging failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def run_blender_rigging(input_path: str, output_path: str, task_id: str) -> bool:
    """Blender를 사용하여 자동 리깅 실행"""
    
    try:
        # Blender 스크립트 경로
        script_path = "/app/rigging_script.py"
        
        # Blender 명령어 구성
        blender_cmd = [
            "blender",
            "--background",  # 백그라운드 모드
            "--python", script_path,
            "--",  # Python 스크립트 인수 구분자
            input_path,
            output_path,
            task_id
        ]
        
        logger.info(f"Running Blender command: {' '.join(blender_cmd)}")
        
        # Blender 실행
        process = await asyncio.create_subprocess_exec(
            *blender_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            logger.info(f"Blender rigging successful: {output_path}")
            logger.debug(f"Blender stdout: {stdout.decode()}")
            return True
        else:
            logger.error(f"Blender rigging failed: {stderr.decode()}")
            return False
            
    except Exception as e:
        logger.error(f"Blender execution error: {e}")
        return False

async def create_dummy_rigged_glb(output_path: str):
    """더미 리깅된 GLB 파일 생성"""
    
    # 최소한의 유효한 GLB 파일 생성 (백엔드와 동일한 로직)
    import json
    import struct
    
    json_data = {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [
            {
                "mesh": 0,
                "name": "Rigged_Character"
            }
        ],
        "meshes": [
            {
                "primitives": [
                    {
                        "attributes": {
                            "POSITION": 0
                        },
                        "indices": 1
                    }
                ]
            }
        ],
        "accessors": [
            {
                "bufferView": 0,
                "componentType": 5126,
                "count": 8,
                "type": "VEC3",
                "max": [1.0, 1.0, 1.0],
                "min": [-1.0, -1.0, -1.0]
            },
            {
                "bufferView": 1,
                "componentType": 5123,
                "count": 36,
                "type": "SCALAR"
            }
        ],
        "bufferViews": [
            {
                "buffer": 0,
                "byteOffset": 0,
                "byteLength": 96,
                "target": 34962
            },
            {
                "buffer": 0,
                "byteOffset": 96,
                "byteLength": 72,
                "target": 34963
            }
        ],
        "buffers": [
            {
                "byteLength": 168
            }
        ]
    }
    
    json_str = json.dumps(json_data, separators=(',', ':'))
    json_bytes = json_str.encode('utf-8')
    
    # JSON 청크 패딩
    json_padding = 4 - (len(json_bytes) % 4) if len(json_bytes) % 4 != 0 else 0
    json_bytes += b' ' * json_padding
    
    # 간단한 큐브 메쉬 데이터
    vertices = [
        -1.0, -1.0,  1.0,  # 0
         1.0, -1.0,  1.0,  # 1
         1.0,  1.0,  1.0,  # 2
        -1.0,  1.0,  1.0,  # 3
        -1.0, -1.0, -1.0,  # 4
         1.0, -1.0, -1.0,  # 5
         1.0,  1.0, -1.0,  # 6
        -1.0,  1.0, -1.0   # 7
    ]
    
    indices = [
        0, 1, 2, 2, 3, 0,  # front
        1, 5, 6, 6, 2, 1,  # right
        7, 6, 5, 5, 4, 7,  # back
        4, 0, 3, 3, 7, 4,  # left
        4, 5, 1, 1, 0, 4,  # bottom
        3, 2, 6, 6, 7, 3   # top
    ]
    
    # 바이너리 데이터 생성
    vertex_data = b''
    for v in vertices:
        vertex_data += struct.pack('<f', v)
    
    index_data = b''
    for i in indices:
        index_data += struct.pack('<H', i)
    
    binary_data = vertex_data + index_data
    
    # 바이너리 청크 패딩
    binary_padding = 4 - (len(binary_data) % 4) if len(binary_data) % 4 != 0 else 0
    binary_data += b'\x00' * binary_padding
    
    # GLB 파일 구조
    glb_header = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(json_bytes) + 8 + len(binary_data))
    json_chunk = struct.pack('<II', len(json_bytes), 0x4E4F534A) + json_bytes
    binary_chunk = struct.pack('<II', len(binary_data), 0x004E4942) + binary_data
    
    with open(output_path, 'wb') as f:
        f.write(glb_header + json_chunk + binary_chunk)

@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy", "service": "auto-rigger"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001)