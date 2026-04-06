from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.utils.db_session import get_db
from app.services.music_service import MusicService
from app.schemas.music import MusicCreate, MusicUpdate, MusicOut
from app.dependencies import get_current_user, get_current_active_superuser
from app.models.user import User

router = APIRouter(prefix="/music", tags=["音乐"])

# ---------- 公开接口 ----------
@router.get("/", response_model=List[MusicOut])
async def list_music(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    service = MusicService(db)
    music_list, _ = await service.get_paginated_music(page, size)
    return [MusicOut.model_validate(m) for m in music_list]

@router.get("/{slug}", response_model=MusicOut)
async def get_music_detail(
    slug: str,
    db: AsyncSession = Depends(get_db)
):
    service = MusicService(db)
    music = await service.get_music_by_slug(slug)
    if not music:
        raise HTTPException(status_code=404, detail="音乐不存在")
    await service.increment_plays(music.id)
    return MusicOut.model_validate(music)

@router.get("/id/{music_id}", response_model=MusicOut)
async def get_music_by_id(
    music_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="权限不足")
    service = MusicService(db)
    music = await service.get_music_by_id(music_id)
    if not music:
        raise HTTPException(status_code=404, detail="音乐不存在")
    return MusicOut.model_validate(music)

# ---------- 后台管理接口 ----------
@router.post("/", response_model=MusicOut, status_code=status.HTTP_201_CREATED)
async def create_music(
    music_data: MusicCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="权限不足")
    service = MusicService(db)
    music = await service.create_music(music_data)
    return MusicOut.model_validate(music)

@router.put("/{music_id}", response_model=MusicOut)
async def update_music(
    music_id: int,
    music_data: MusicUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="权限不足")
    service = MusicService(db)
    music = await service.update_music(music_id, music_data)
    if not music:
        raise HTTPException(status_code=404, detail="音乐不存在")
    return MusicOut.model_validate(music)

@router.delete("/{music_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_music(
    music_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="权限不足")
    service = MusicService(db)
    deleted = await service.delete_music(music_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="音乐不存在")