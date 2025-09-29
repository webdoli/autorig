#!/usr/bin/env python3
"""
Blender Auto-rigging Service Wrapper
"""

import subprocess
import sys
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_blender_script(task_id: str, mesh_path: str) -> str:
    """Blender 스크립트 실행"""
    
    try:
        # Blender 명령 구성
        cmd = [
            "blender",
            "--background",
            "--python", "/app/autorig.py",
            "--",
            task_id,
            mesh_path
        ]
        
        logger.info(f"Running command: {' '.join(cmd)}")
        
        # Blender 실행
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5분 타임아웃
        )
        
        if result.returncode == 0:
            # 성공적인 출력에서 파일 경로 추출
            output_lines = result.stdout.strip().split('\n')
            for line in output_lines:
                if line.startswith('SUCCESS:'):
                    return line.split('SUCCESS:', 1)[1].strip()
            
            # SUCCESS 메시지가 없으면 기본 경로 반환
            return f"/app/shared/outputs/{task_id}_rigged.glb"
        else:
            logger.error(f"Blender failed with code {result.returncode}")
            logger.error(f"STDOUT: {result.stdout}")
            logger.error(f"STDERR: {result.stderr}")
            raise Exception(f"Blender process failed: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        logger.error("Blender process timed out")
        raise Exception("Rigging process timed out")
    except Exception as e:
        logger.error(f"Error running Blender: {e}")
        raise

def main():
    """메인 함수"""
    
    if len(sys.argv) != 3:
        print("Usage: python rigging_service.py <task_id> <mesh_path>")
        sys.exit(1)
    
    task_id = sys.argv[1]
    mesh_path = sys.argv[2]
    
    try:
        result_path = run_blender_script(task_id, mesh_path)
        print(f"Rigging completed: {result_path}")
        
    except Exception as e:
        print(f"Rigging failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()