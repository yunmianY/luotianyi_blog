import request from './request';
import {type Tag } from './tags';

export interface PostDetail extends Post {
  content_md: string;
  tags: Tag[];
}

export interface Post {
  id: number;
  title: string;
  slug: string;
  summary?: string;
  cover_image?: string;
  content_md?: string;
  views: number;
  likes: number;
  status: 'draft' | 'published' | 'pending';
  author_id: number;
  published_at?: string;
  created_at: string;
  updated_at: string;
}

export interface PostCreate {
  title: string;
  content_md: string;
  summary?: string;
  cover_image?: string;
  status?: 'draft' | 'published';
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// 后台获取文章列表（可筛选状态）
export const getAdminPosts = (page: number, size: number, status?: string) => {
  const params: any = { page, size };
  if (status) params.status_filter = status;
  return request.get<any, PaginatedResponse<Post>>('/posts/admin/list', { params });
};

// 获取文章详情（包含 tags）
export const getPostById = (id: number) => {
  return request.get<any, PostDetail>(`/posts/id/${id}`);
};

// 创建文章
export const createPost = (data: PostCreate) => {
  return request.post<any, Post>('/posts/', data);
};

// 更新文章
export const updatePost = (id: number, data: Partial<PostCreate>) => {
  return request.put<any, Post>(`/posts/${id}`, data);
};

// 删除文章
export const deletePost = (id: number) => {
  return request.delete(`/posts/${id}`);
};

// 为文章添加标签
export const addTagsToPost = (postId: number, tagIds: number[]) => {
  return request.post<any, Tag[]>(`/tags/posts/${postId}/tags`, tagIds);
};

// 从文章移除标签
export const removeTagFromPost = (postId: number, tagId: number) => {
  return request.delete(`/tags/posts/${postId}/tags/${tagId}`);
};


// 前台：获取已发布文章列表（分页）
export const getPosts = (page: number, size: number) => {
  return request.get<any, PaginatedResponse<Post>>('/posts/', { params: { page, size } });
};

// 前台：根据 slug 获取文章详情
export const getPostBySlug = (slug: string) => {
  return request.get<any, PostDetail>(`/posts/${slug}`);
};

