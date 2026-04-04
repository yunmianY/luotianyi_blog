from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.utils.db_session import get_db
from app.services.gallery_service import GalleryService
from app.schemas.gallery import GalleryCreate, GalleryUpdate, GalleryOut
from app.dependencies import get_current_active_superuser

router = APIRouter(prefix="/gallery", tags=["图库"])

# 公开接口
@router.get("/", response_model=List[GalleryOut])
async def list_gallery(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    service = GalleryService(db)
    images, _ = await service.get_paginated_images(page, size)
    return [GalleryOut.model_validate(img) for img in images]

@router.get("/carousel", response_model=List[GalleryOut])
async def get_carousel_images(
    db: AsyncSession = Depends(get_db)
):
    service = GalleryService(db)
    images, _ = await service.get_paginated_images(page=1, size=10, carousel_only=True)
    return [GalleryOut.model_validate(img) for img in images]

@router.post("/{image_id}/like")
async def like_image(
    image_id: int,
    db: AsyncSession = Depends(get_db)
):
    service = GalleryService(db)
    await service.increment_likes(image_id)
    return {"message": "点赞成功"}

# 管理接口（需要管理员）
@router.post("/", response_model=GalleryOut, status_code=status.HTTP_201_CREATED)
async def create_image(
    data: GalleryCreate,
    current_user = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    service = GalleryService(db)
    return await service.create_image(data)

@router.put("/{image_id}", response_model=GalleryOut)
async def update_image(
    image_id: int,
    data: GalleryUpdate,
    current_user = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    service = GalleryService(db)
    image = await service.update_image(image_id, data)
    if not image:
        raise HTTPException(404, "图片不存在")
    return image

@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image(
    image_id: int,
    current_user = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    service = GalleryService(db)
    deleted = await service.delete_image(image_id)
    if not deleted:
        raise HTTPException(404, "图片不存在")