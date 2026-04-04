import request from './request';

export interface Tag {
  id: number;
  name: string;
  slug: string;
  description?: string;
  created_at: string;
}

// 获取所有标签
export const getTags = () => {
  return request.get<any, Tag[]>('/tags/');
};

// 创建标签
export const createTag = (data: { name: string; description?: string }) => {
  return request.post<any, Tag>('/tags/', data);
};

// 更新标签
export const updateTag = (id: number, data: { name?: string; description?: string }) => {
  return request.put<any, Tag>(`/tags/${id}`, data);
};

// 删除标签
export const deleteTag = (id: number) => {
  return request.delete(`/tags/${id}`);
};