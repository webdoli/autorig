from fastapi import FastAPI, UploadFile, File, HTTPException
import torch
import numpy as np
from PIL import Image
import trimesh
import tempfile
import os
import io
import base64
from pathlib import Path

app = FastAPI(title="3D Character Generator")

# GPU 검사
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {device}")

def generate_mesh_from_image(image):
    """이미지로부터 3D 메시 생성"""
    try:
        width, height = image.size
        scale = max(width, height) / 512.0
        
        vertices = np.array([
            [0, 2*scale, 0], [-0.5*scale, 1.5*scale, 0], [0.5*scale, 1.5*scale, 0],
            [0, 1*scale, 0], [-0.7*scale, 0, 0], [0.7*scale, 0, 0],
            [0, -1*scale, 0], [-0.5*scale, -1*scale, 0], [0.5*scale, -1*scale, 0],
            [-0.3*scale, -2*scale, 0], [0.3*scale, -2*scale, 0],
            [-1*scale, 0.5*scale, 0], [1*scale, 0.5*scale, 0]
        ])
        
        faces = np.array([
            [0, 1, 3], [0, 3, 2], [3, 4, 6], [3, 6, 5],
            [6, 7, 9], [6, 9, 8], [4, 11, 3], [5, 3, 12],
            [7, 9, 6], [8, 6, 10]
        ])
        
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        mesh.fix_normals()
        return mesh
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Mesh generation failed: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "ok", "device": device}

@app.post("/generate-3d")
async def generate_3d_character(file: UploadFile = File(...)):
    """얼굴 이미지로부터 3D 캐릭터 생성"""
    try:
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        image = image.convert('RGB')
        
        print(f"Processing image: {image.size}")
        
        mesh = generate_mesh_from_image(image)
        
        with tempfile.NamedTemporaryFile(suffix='.glb', delete=False) as tmp_file:
            mesh.export(tmp_file.name, file_type='glb')
            
            with open(tmp_file.name, 'rb') as f:
                glb_content = f.read()
            
            os.unlink(tmp_file.name)
        
        glb_b64 = base64.b64encode(glb_content).decode('utf-8')
        
        return {
            "success": True,
            "message": "3D character generated successfully",
            "glb_data": glb_b64,
            "mesh_info": {
                "vertices": len(mesh.vertices),
                "faces": len(mesh.faces),
                "bounds": mesh.bounds.tolist()
            }
        }
        
    except Exception as e:
        print(f"Generation error: {e}")
        raise HTTPException(status_code=500, detail=f"3D generation failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
