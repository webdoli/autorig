# 덮어쓰기할 내용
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
import aiohttp
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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

for dir_path in [UPLOAD_DIR, OUTPUT_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

class TaskStatus:
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

# 서비스 URL 정의
CHARACTER_GENERATOR_URL = "http://character-generator:5000/generate"
AUTO_RIGGER_URL = "http://auto-rigger:5001/rig"

@app.get("/")
async def root():
    return {"message": "AutoRig API is running"}

@app.post("/upload-face")
async def upload_face_image(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Image file required")
    
    task_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{task_id}_{file.filename}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    task_data = {"task_id": task_id, "status": TaskStatus.PENDING, "progress": 0, "message": "Task queued"}
    redis_client.setex(f"task:{task_id}", 3600, json.dumps(task_data))
    
    background_tasks.add_task(process_3d_character, task_id, str(file_path))
    
    return {"task_id": task_id, "status": "queued"}

async def process_3d_character(task_id: str, input_file: str):
    """실제 서비스들을 호출하는 3D 캐릭터 생성 및 리깅 파이프라인"""
    try:
        # 1. 3D 캐릭터 생성 서비스 호출
        update_task_status(task_id, TaskStatus.PROCESSING, 10, "Generating 3D model from image...")
        character_file = await call_generation_service(task_id, input_file)
        if not character_file:
            raise Exception("3D character generation failed.")

        # 2. 자동 리깅 서비스 호출
        update_task_status(task_id, TaskStatus.PROCESSING, 50, "Auto-rigging character with Blender...")
        rigged_file = await call_rigging_service(task_id, character_file)
        if not rigged_file:
            raise Exception("Auto-rigging failed.")

        # 3. 완료
        update_task_status(task_id, TaskStatus.COMPLETED, 100, "Character is ready!", output_file=rigged_file)

    except Exception as e:
        logger.error(f"Task {task_id} failed: {e}")
        update_task_status(task_id, TaskStatus.FAILED, 0, f"Error: {str(e)}")

async def call_generation_service(task_id: str, file_path: str) -> Optional[str]:
    """character-generator 서비스를 호출하는 함수"""
    async with aiohttp.ClientSession() as session:
        with open(file_path, 'rb') as f:
            data = aiohttp.FormData()
            data.add_field('file', f, filename=os.path.basename(file_path))
            data.add_field('task_id', task_id)
            try:
                async with session.post(CHARACTER_GENERATOR_URL, data=data, timeout=600) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('output_file')
                    else:
                        logger.error(f"Generation service failed with status {response.status}: {await response.text()}")
                        return None
            except Exception as e:
                logger.error(f"Error calling generation service: {e}")
                return None

async def call_rigging_service(task_id: str, character_file: str) -> Optional[str]:
    """auto-rigger 서비스를 호출하는 함수"""
    async with aiohttp.ClientSession() as session:
        with open(character_file, 'rb') as f:
            data = aiohttp.FormData()
            data.add_field('file', f, filename=os.path.basename(character_file))
            data.add_field('task_id', task_id)
            try:
                async with session.post(AUTO_RIGGER_URL, data=data, timeout=600) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('output_file')
                    else:
                        logger.error(f"Rigging service failed with status {response.status}: {await response.text()}")
                        return None
            except Exception as e:
                logger.error(f"Error calling rigging service: {e}")
                return None

def update_task_status(task_id: str, status: str, progress: int, message: str, output_file: str = None):
    task_data = json.loads(redis_client.get(f"task:{task_id}") or "{}")
    task_data.update({
        "status": status,
        "progress": progress,
        "message": message,
    })
    if output_file:
        task_data["output_file"] = output_file
    redis_client.setex(f"task:{task_id}", 3600, json.dumps(task_data))

@app.get("/task-status/{task_id}")
async def get_task_status(task_id: str):
    task_data = redis_client.get(f"task:{task_id}")
    if not task_data:
        raise HTTPException(status_code=404, detail="Task not found")
    return json.loads(task_data)

@app.get("/download/{task_id}")
async def download_result(task_id: str):
    task_data = redis_client.get(f"task:{task_id}")
    if not task_data:
        raise HTTPException(status_code=404, detail="Task not found")
    task_info = json.loads(task_data)
    if task_info["status"] != TaskStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Task not completed yet")
    output_file = task_info.get("output_file")
    if not output_file or not os.path.exists(output_file):
        raise HTTPException(status_code=404, detail="Output file not found")
    return FileResponse(path=output_file, filename=os.path.basename(output_file), media_type="model/gltf-binary")