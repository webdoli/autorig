import torch
import numpy as np
from PIL import Image
import trimesh
import os
from pathlib import Path
import logging

# Trellis 관련 import (실제 환경에서는 설치 필요)
# from trellis import TrellisModel, generate_3d_from_image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CharacterGenerator:
    """3D 캐릭터 생성 클래스"""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        # Trellis 모델 초기화 (실제 환경에서 구현)
        # self.model = TrellisModel.from_pretrained("trellis-3d")
        # self.model.to(self.device)
        
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """이미지 전처리"""
        
        try:
            # 이미지 로드
            image = Image.open(image_path)
            
            # RGBA로 변환 (투명 배경 지원)
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            
            # 크기 조정 (512x512)
            image = image.resize((512, 512), Image.Resampling.LANCZOS)
            
            # 배경 제거 (얼굴 중심)
            image_array = np.array(image)
            
            return image_array
            
        except Exception as e:
            logger.error(f"Image preprocessing error: {e}")
            raise
    
    def generate_3d_mesh(self, image_array: np.ndarray, task_id: str) -> str:
        """3D 메시 생성"""
        
        try:
            logger.info(f"Generating 3D character for task {task_id}")
            
            # Trellis를 사용한 3D 생성 (실제 구현)
            # with torch.no_grad():
            #     mesh_data = self.model.generate(
            #         image=torch.tensor(image_array).to(self.device),
            #         num_inference_steps=50,
            #         guidance_scale=7.5
            #     )
            
            # 시뮬레이션: 간단한 3D 메시 생성
            vertices = np.array([
                [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],  # 바닥면
                [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]   # 상단면
            ], dtype=np.float32)
            
            faces = np.array([
                [0, 1, 2], [0, 2, 3],  # 바닥면
                [4, 5, 6], [4, 6, 7],  # 상단면
                [0, 1, 5], [0, 5, 4],  # 측면들
                [1, 2, 6], [1, 6, 5],
                [2, 3, 7], [2, 7, 6],
                [3, 0, 4], [3, 4, 7]
            ], dtype=np.int32)
            
            # 메시 생성
            mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
            
            # 출력 파일 경로
            output_path = f"/app/shared/outputs/{task_id}_character.obj"
            
            # 메시 저장
            mesh.export(output_path)
            
            logger.info(f"3D character saved to {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"3D generation error: {e}")
            raise
    
    def process_character_request(self, task_id: str, image_path: str) -> str:
        """캐릭터 생성 요청 처리"""
        
        try:
            # 이미지 전처리
            image_array = self.preprocess_image(image_path)
            
            # 3D 메시 생성
            output_path = self.generate_3d_mesh(image_array, task_id)
            
            return output_path
            
        except Exception as e:
            logger.error(f"Character generation failed: {e}")
            raise


def main():
    """메인 실행 함수"""
    
    generator = CharacterGenerator()
    
    # 테스트용 이미지 경로 (실제 환경에서는 API를 통해 받음)
    test_image = "/app/shared/uploads/test_face.jpg"
    
    if os.path.exists(test_image):
        try:
            result = generator.process_character_request("test_task", test_image)
            print(f"Character generated: {result}")
        except Exception as e:
            print(f"Generation failed: {e}")
    else:
        print("Test image not found")


if __name__ == "__main__":
    main()