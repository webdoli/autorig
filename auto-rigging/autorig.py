import bpy
import bmesh
import os
import sys
from mathutils import Vector, Matrix
import logging

# Blender 환경에서의 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AutoRigger:
    """자동 리깅 클래스"""
    
    def __init__(self):
        """Blender 환경 초기화"""
        # 기본 씬 정리
        self.clear_scene()
        
    def clear_scene(self):
        """씬의 모든 오브젝트 삭제"""
        try:
            bpy.ops.object.select_all(action='SELECT')
            bpy.ops.object.delete(use_global=False)
            logger.info("Scene cleared")
        except Exception as e:
            logger.error(f"Error clearing scene: {e}")
    
    def import_mesh(self, mesh_path: str) -> bool:
        """3D 메시 임포트"""
        try:
            file_ext = os.path.splitext(mesh_path)[1].lower()
            
            if file_ext == '.obj':
                bpy.ops.import_scene.obj(filepath=mesh_path)
            elif file_ext == '.fbx':
                bpy.ops.import_scene.fbx(filepath=mesh_path)
            elif file_ext == '.dae':
                bpy.ops.wm.collada_import(filepath=mesh_path)
            else:
                logger.error(f"Unsupported file format: {file_ext}")
                return False
            
            logger.info(f"Mesh imported: {mesh_path}")
            return True
            
        except Exception as e:
            logger.error(f"Import error: {e}")
            return False
    
    def prepare_mesh_for_rigging(self):
        """리깅을 위한 메시 준비"""
        try:
            # 활성 오브젝트 선택
            if not bpy.context.active_object:
                if bpy.context.scene.objects:
                    bpy.context.view_layer.objects.active = bpy.context.scene.objects[0]
                else:
                    logger.error("No objects in scene")
                    return False
            
            obj = bpy.context.active_object
            
            # 메시 타입 확인
            if obj.type != 'MESH':
                logger.error("Active object is not a mesh")
                return False
            
            # Edit 모드로 전환
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')
            
            # 메시 검증 및 수정
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.remove_doubles()  # 중복 버텍스 제거
            bpy.ops.mesh.fill_holes()      # 구멍 메우기
            bpy.ops.mesh.normals_make_consistent(inside=False)  # 법선 일관성
            
            # Object 모드로 복귀
            bpy.ops.object.mode_set(mode='OBJECT')
            
            logger.info("Mesh prepared for rigging")
            return True
            
        except Exception as e:
            logger.error(f"Mesh preparation error: {e}")
            return False
    
    def create_humanoid_armature(self) -> bool:
        """휴머노이드 아마추어 생성"""
        try:
            # 커서를 원점으로 이동
            bpy.context.scene.cursor.location = (0, 0, 0)
            
            # 아마추어 추가
            bpy.ops.object.armature_add(enter_editmode=True, align='WORLD', location=(0, 0, 0))
            armature = bpy.context.active_object
            armature.name = "Character_Armature"
            
            # Edit 모드에서 본 생성
            bpy.ops.object.mode_set(mode='EDIT')
            
            # 기본 본 삭제
            bpy.ops.armature.select_all(action='SELECT')
            bpy.ops.armature.delete()
            
            # 휴머노이드 본 구조 생성
            bones_data = self.get_humanoid_bone_structure()
            
            for bone_name, bone_data in bones_data.items():
                bpy.ops.armature.bone_primitive_add(name=bone_name)
                bone = armature.data.edit_bones[bone_name]
                
                # 본 위치 설정
                bone.head = Vector(bone_data['head'])
                bone.tail = Vector(bone_data['tail'])
                
                # 부모 설정
                if bone_data['parent']:
                    bone.parent = armature.data.edit_bones[bone_data['parent']]
            
            # Object 모드로 복귀
            bpy.ops.object.mode_set(mode='OBJECT')
            
            logger.info("Humanoid armature created")
            return True
            
        except Exception as e:
            logger.error(f"Armature creation error: {e}")
            return False
    
    def get_humanoid_bone_structure(self) -> dict:
        """휴머노이드 본 구조 정의"""
        return {
            'Root': {
                'head': [0, 0, 0],
                'tail': [0, 0, 0.1],
                'parent': None
            },
            'Spine': {
                'head': [0, 0, 0.1],
                'tail': [0, 0, 1.0],
                'parent': 'Root'
            },
            'Spine1': {
                'head': [0, 0, 1.0],
                'tail': [0, 0, 1.3],
                'parent': 'Spine'
            },
            'Spine2': {
                'head': [0, 0, 1.3],
                'tail': [0, 0, 1.6],
                'parent': 'Spine1'
            },
            'Neck': {
                'head': [0, 0, 1.6],
                'tail': [0, 0, 1.8],
                'parent': 'Spine2'
            },
            'Head': {
                'head': [0, 0, 1.8],
                'tail': [0, 0, 2.0],
                'parent': 'Neck'
            },
            # 팔 (왼쪽)
            'LeftShoulder': {
                'head': [0.15, 0, 1.5],
                'tail': [0.4, 0, 1.4],
                'parent': 'Spine2'
            },
            'LeftUpperArm': {
                'head': [0.4, 0, 1.4],
                'tail': [0.7, 0, 1.1],
                'parent': 'LeftShoulder'
            },
            'LeftLowerArm': {
                'head': [0.7, 0, 1.1],
                'tail': [1.0, 0, 0.9],
                'parent': 'LeftUpperArm'
            },
            'LeftHand': {
                'head': [1.0, 0, 0.9],
                'tail': [1.1, 0, 0.9],
                'parent': 'LeftLowerArm'
            },
            # 팔 (오른쪽)
            'RightShoulder': {
                'head': [-0.15, 0, 1.5],
                'tail': [-0.4, 0, 1.4],
                'parent': 'Spine2'
            },
            'RightUpperArm': {
                'head': [-0.4, 0, 1.4],
                'tail': [-0.7, 0, 1.1],
                'parent': 'RightShoulder'
            },
            'RightLowerArm': {
                'head': [-0.7, 0, 1.1],
                'tail': [-1.0, 0, 0.9],
                'parent': 'RightUpperArm'
            },
            'RightHand': {
                'head': [-1.0, 0, 0.9],
                'tail': [-1.1, 0, 0.9],
                'parent': 'RightLowerArm'
            },
            # 다리 (왼쪽)
            'LeftThigh': {
                'head': [0.1, 0, 0.0],
                'tail': [0.1, 0, -0.5],
                'parent': 'Root'
            },
            'LeftShin': {
                'head': [0.1, 0, -0.5],
                'tail': [0.1, 0, -1.0],
                'parent': 'LeftThigh'
            },
            'LeftFoot': {
                'head': [0.1, 0, -1.0],
                'tail': [0.1, 0.2, -1.0],
                'parent': 'LeftShin'
            },
            # 다리 (오른쪽)
            'RightThigh': {
                'head': [-0.1, 0, 0.0],
                'tail': [-0.1, 0, -0.5],
                'parent': 'Root'
            },
            'RightShin': {
                'head': [-0.1, 0, -0.5],
                'tail': [-0.1, 0, -1.0],
                'parent': 'RightThigh'
            },
            'RightFoot': {
                'head': [-0.1, 0, -1.0],
                'tail': [-0.1, 0.2, -1.0],
                'parent': 'RightShin'
            }
        }
    
    def auto_weight_paint(self) -> bool:
        """자동 가중치 페인팅"""
        try:
            # 메시 오브젝트 찾기
            mesh_obj = None
            armature_obj = None
            
            for obj in bpy.context.scene.objects:
                if obj.type == 'MESH':
                    mesh_obj = obj
                elif obj.type == 'ARMATURE':
                    armature_obj = obj
            
            if not mesh_obj or not armature_obj:
                logger.error("Mesh or armature not found")
                return False
            
            # 메시 선택 및 활성화
            bpy.context.view_layer.objects.active = mesh_obj
            bpy.ops.object.select_all(action='DESELECT')
            mesh_obj.select_set(True)
            armature_obj.select_set(True)
            
            # Armature modifier 추가
            modifier = mesh_obj.modifiers.new(name="Armature", type='ARMATURE')
            modifier.object = armature_obj
            
            # 자동 가중치 생성
            bpy.ops.object.parent_set(type='ARMATURE_AUTO')
            
            logger.info("Auto weight painting completed")
            return True
            
        except Exception as e:
            logger.error(f"Auto weight painting error: {e}")
            return False
    
    def export_rigged_model(self, task_id: str) -> str:
        """리깅된 모델 내보내기"""
        try:
            output_path = f"/app/shared/outputs/{task_id}_rigged.glb"
            
            # 모든 오브젝트 선택
            bpy.ops.object.select_all(action='SELECT')
            
            # GLB 형식으로 내보내기
            bpy.ops.export_scene.gltf(
                filepath=output_path,
                check_existing=False,
                export_format='GLB',
                export_selected=True,
                export_apply=True,
                export_animations=True,
                export_skins=True,
                export_morph=False
            )
            
            logger.info(f"Rigged model exported: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Export error: {e}")
            raise
    
    def process_rigging_request(self, task_id: str, mesh_path: str) -> str:
        """리깅 요청 처리"""
        try:
            logger.info(f"Starting rigging process for task: {task_id}")
            
            # 1. 메시 임포트
            if not self.import_mesh(mesh_path):
                raise Exception("Failed to import mesh")
            
            # 2. 메시 준비
            if not self.prepare_mesh_for_rigging():
                raise Exception("Failed to prepare mesh")
            
            # 3. 아마추어 생성
            if not self.create_humanoid_armature():
                raise Exception("Failed to create armature")
            
            # 4. 자동 가중치 페인팅
            if not self.auto_weight_paint():
                raise Exception("Failed to auto weight paint")
            
            # 5. 리깅된 모델 내보내기
            output_path = self.export_rigged_model(task_id)
            
            logger.info(f"Rigging completed: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Rigging process failed: {e}")
            raise


def main():
    """메인 실행 함수"""
    try:
        # 명령행 인수에서 task_id와 mesh_path 가져오기
        if len(sys.argv) < 3:
            print("Usage: blender --background --python autorig.py -- <task_id> <mesh_path>")
            sys.exit(1)
        
        # '--' 이후의 인수 찾기
        try:
            separator_index = sys.argv.index('--')
            task_id = sys.argv[separator_index + 1]
            mesh_path = sys.argv[separator_index + 2]
        except (ValueError, IndexError):
            task_id = "test_task"
            mesh_path = "/app/shared/outputs/test_task_character.obj"
        
        # 자동 리깅 실행
        rigger = AutoRigger()
        result = rigger.process_rigging_request(task_id, mesh_path)
        
        print(f"SUCCESS: {result}")
        
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()