import request from './request';

export interface Music {
  id: number;
  title: string;
  slug: string;
  producer: string;
  style: string;
  bilibili_id: string;
  cover: string;
  lyrics: string;
  release_date: string;
  plays: number;
  likes: number;
  created_at: string;
  updated_at: string;
}

export type MusicCreate = Omit<Music, 'id' | 'slug' | 'plays' | 'likes' | 'created_at' | 'updated_at'>;
export type MusicUpdate = Partial<MusicCreate>;

// 前台获取音乐列表
export const getMusicList = (page: number, size: number) => {
  return request.get<any, Music[]>('/music/', { params: { page, size } });
};

// 前台获取音乐详情
export const getMusicBySlug = (slug: string) => {
  return request.get<any, Music>(`/music/${slug}`);
};

// 后台创建
export const createMusic = (data: MusicCreate) => {
  return request.post<any, Music>('/music/', data);
};

// 后台更新
export const updateMusic = (id: number, data: MusicUpdate) => {
  return request.put<any, Music>(`/music/${id}`, data);
};

// 后台删除
export const deleteMusic = (id: number) => {
  return request.delete(`/music/${id}`);
};

// 后台根据 ID 获取音乐详情
export const getMusicById = (id: number) => {
  return request.get<any, Music>(`/music/id/${id}`);
};