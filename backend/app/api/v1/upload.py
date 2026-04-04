# backend/app/api/v1/upload.py（完整版）
import os
import shutil
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies import get_current_active_superuser
from app.utils.db_session import get_db
from app.services.gallery_service import GalleryService
from app.schemas.gallery import GalleryCreate, GalleryOut
from PIL import Image

router = APIRouter(prefix="/upload", tags=["上传"])

UPLOAD_DIR = "static/uploads"
THUMB_DIR = "static/thumbnails"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(THUMB_DIR, exist_ok=True)


@router.post("/image", response_model=GalleryOut, status_code=status.HTTP_201_CREATED)
async def upload_image(
        request: Request,
        file: UploadFile = File(...),
        description: str = None,
        artist: str = None,
        is_carousel: bool = False,
        current_user=Depends(get_current_active_superuser),
        db: AsyncSession = Depends(get_db)
):
    # 1. 验证文件类型
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只能上传图片文件")

    # 2. 验证文件大小
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过 10MB")

    # 3. 验证文件扩展名
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ['.jpg', '.jpeg', '.png', '.gif']:
        raise HTTPException(status_code=400, detail="只支持 jpg/png/gif 格式")

    # 4. 保存原图
    file_name = f"{uuid.uuid4().hex}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, file_name)

    await file.seek(0)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 5. 生成缩略图
    thumb_name = f"thumb_{file_name}"
    thumb_path = os.path.join(THUMB_DIR, thumb_name)
    try:
        with Image.open(file_path) as img:
            img.thumbnail((300, 300))
            img.save(thumb_path)
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"生成缩略图失败: {str(e)}")

    # 6. ✅ 获取完整 URL
    base_url = str(request.base_url).rstrip('/')
    image_url = f"{base_url}/static/uploads/{file_name}"
    thumbnail_url = f"{base_url}/static/thumbnails/{thumb_name}"

    # 7. 创建图库记录
    service = GalleryService(db)
    gallery_data = GalleryCreate(
        image_url=image_url,
        thumbnail_url=thumbnail_url,
        description=description,
        artist=artist,
        is_carousel=is_carousel
    )
    new_image = await service.create_image(gallery_data)

    return new_image