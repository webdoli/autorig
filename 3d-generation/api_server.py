from fastapi import FastAPI, File, UploadFile, Form
import asyncio
import os
from pathlib import Path
import logging
from character_generator import CharacterGenerator

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="3D Character Generator Service", version="1.0.0")

# 캐릭터 생성기 초기화
generator = CharacterGenerator()

# 디렉토리 설정
UPLOAD_DIR = Path("/app/shared/uploads")
OUTPUT_DIR = Path("/app/shared/outputs")

@app.get("/")
async def root():
    """서비스 상태 확인"""
    return {"message": "3D Character Generator Service", "status": "running"}

@app.post("/generate")
async def generate_character(
    file: UploadFile = File(...),
    task_id: str = Form(...)
):
    """3D 캐릭터 생성"""
    
    try:
        logger.info(f"Received generation request for task {task_id}")
        
        # 업로드된 파일 저장
        file_path = UPLOAD_DIR / f"{task_id}_{file.filename}"
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 3D 캐릭터 생성
        output_path = generator.process_character_request(task_id, str(file_path))
        
        logger.info(f"Character generation completed: {output_path}")
        
        return {
            "status": "success",
            "task_id": task_id,
            "output_file": output_path,
            "message": "3D character generated successfully"
        }
        
    except Exception as e:
        logger.error(f"Character generation failed: {e}")
        return {
            "status": "error", 
            "task_id": task_id,
            "message": str(e)
        }

@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy", "service": "3d-character-generator"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)