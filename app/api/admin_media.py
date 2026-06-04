from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
import aiofiles
import os
import uuid
from app.api.deps import get_current_admin

router = APIRouter(prefix="/admin/media", tags=["Admin Media"])

UPLOAD_DIR = "static/uploads"

@router.post("/upload")
async def upload_image(file: UploadFile = File(...), admin = Depends(get_current_admin)):
    # Проверка типа файла
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Генерация уникального имени
    file_extension = file.filename.split(".")[-1]
    file_name = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, file_name)
    
    # Асинхронная запись
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await file.read()
        await out_file.write(content)
        
    return {"url": f"/static/uploads/{file_name}"}