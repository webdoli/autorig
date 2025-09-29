from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import asyncio
import uuid
import os
import shutil
from pathlib import Path
import redis
import json
from typing import Optional
import uvicorn
import struct

app = FastAPI(title="AutoRig 3D Character Generator", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis 연결
redis_client = redis.Redis(host='redis', port=6379, decode_responses=True)

# 디렉토리 설정
SHARED_DIR = Path("/app/shared")
UPLOAD_DIR = SHARED_DIR / "uploads"
OUTPUT_DIR = SHARED_DIR / "outputs"
TEMP_DIR = SHARED_DIR / "temp"

# 디렉토리 생성
for dir_path in [UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)


class TaskStatus:
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@app.get("/")
async def root():
    return {"message": "AutoRig 3D Character Generator API"}


@app.post("/upload-face")
async def upload_face_image(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """얼굴 이미지 업로드 및 3D 캐릭터 생성 시작"""
    
    # 파일 검증
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Image file required")
    
    # 고유 작업 ID 생성
    task_id = str(uuid.uuid4())
    
    # 파일 저장
    file_path = UPLOAD_DIR / f"{task_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 작업 상태 초기화
    task_data = {
        "task_id": task_id,
        "status": TaskStatus.PENDING,
        "input_file": str(file_path),
        "progress": 0,
        "message": "Task queued"
    }
    
    redis_client.setex(f"task:{task_id}", 3600, json.dumps(task_data))
    
    # 백그라운드 작업 시작
    background_tasks.add_task(process_3d_character, task_id, str(file_path))
    
    return {"task_id": task_id, "status": "queued"}


async def process_3d_character(task_id: str, input_file: str):
    """3D 캐릭터 생성 및 리깅 프로세스"""
    
    try:
        # 상태 업데이트: 3D 생성 시작
        update_task_status(task_id, TaskStatus.PROCESSING, 10, "Starting 3D character generation...")
        
        # 1. 3D 캐릭터 생성 (Trellis 사용)
        character_file = await generate_3d_character(task_id, input_file)
        
        if not character_file:
            raise Exception("3D character generation failed")
        
        # 상태 업데이트: 자동 리깅 시작
        update_task_status(task_id, TaskStatus.PROCESSING, 50, "Starting auto-rigging...")
        
        # 2. 자동 리깅 (Blender 사용)
        rigged_file = await auto_rig_character(task_id, character_file)
        
        if not rigged_file:
            raise Exception("Auto-rigging failed")
        
        # 상태 업데이트: 완료
        update_task_status(
            task_id, 
            TaskStatus.COMPLETED, 
            100, 
            "Character generation completed",
            output_file=rigged_file
        )
        
    except Exception as e:
        update_task_status(task_id, TaskStatus.FAILED, 0, f"Error: {str(e)}")


async def generate_3d_character(task_id: str, input_file: str) -> Optional[str]:
    """3D 캐릭터 생성 서비스 호출"""
    
    try:
        # 3D 생성 서비스와 통신 (여기서는 시뮬레이션)
        # 실제로는 character-generator 서비스에 HTTP 요청을 보냄
        
        output_file = OUTPUT_DIR / f"{task_id}_character.obj"
        
        # 시뮬레이션을 위한 대기 시간
        await asyncio.sleep(5)
        
        # 더미 3D 파일 생성 (실제로는 Trellis 결과)
        with open(output_file, "w") as f:
            f.write("# Generated 3D Character Model\n")
        
        return str(output_file)
        
    except Exception as e:
        print(f"3D generation error: {e}")
        return None


async def auto_rig_character(task_id: str, character_file: str) -> Optional[str]:
    """자동 리깅 서비스 호출"""
    
    try:
        # 자동 리깅 서비스와 통신
        output_file = OUTPUT_DIR / f"{task_id}_rigged.glb"
        
        # 시뮬레이션을 위한 대기 시간
        await asyncio.sleep(3)
        
        # 더미 GLB 파일 생성 (최소한의 유효한 GLB 구조)
        # 실제로는 리깅 서비스에서 생성된 GLB를 받아옴
        create_dummy_glb(output_file)
        
        return str(output_file)
        
    except Exception as e:
        print(f"Auto-rigging error: {e}")
        return None


def create_dummy_glb(output_path):
    """유효한 더미 GLB 파일 생성"""
    
    # 최소한의 GLB 헤더와 JSON 청크를 가진 유효한 GLB 파일 생성
    # 실제 환경에서는 이 부분이 Blender/리깅 서비스에서 생성됩니다
    
    json_data = {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [
            {
                "mesh": 0,
                "name": "Dummy_Character"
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
    
    # 버이너리 데이터 생성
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


def update_task_status(task_id: str, status: str, progress: int, message: str, output_file: str = None):
    """작업 상태 업데이트"""
    
    task_data = {
        "task_id": task_id,
        "status": status,
        "progress": progress,
        "message": message
    }
    
    if output_file:
        task_data["output_file"] = output_file
    
    redis_client.setex(f"task:{task_id}", 3600, json.dumps(task_data))


@app.get("/task-status/{task_id}")
async def get_task_status(task_id: str):
    """작업 상태 확인"""
    
    task_data = redis_client.get(f"task:{task_id}")
    
    if not task_data:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return json.loads(task_data)


@app.get("/download/{task_id}")
async def download_result(task_id: str):
    """완성된 3D 캐릭터 파일 다운로드"""
    
    task_data = redis_client.get(f"task:{task_id}")
    
    if not task_data:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_info = json.loads(task_data)
    
    if task_info["status"] != TaskStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Task not completed")
    
    output_file = task_info.get("output_file")
    
    if not output_file or not os.path.exists(output_file):
        raise HTTPException(status_code=404, detail="Output file not found")
    
    return FileResponse(
        path=output_file,
        filename=f"{task_id}_character.glb",
        media_type="application/octet-stream"
    )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)