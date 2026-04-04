import request from './request';

export interface Comment {
  id: number;
  user_id: number;
  user_name: string;
  target_type: 'post' | 'music' | 'gallery';
  target_id: number;
  content: string;
  sentiment: 'positive' | 'neutral' | 'negative';
  status: 'pending' | 'approved' | 'spam';
  created_at: string;
  updated_at?: string;
}

export interface PaginatedComments {
  items: Comment[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// 获取评论列表（管理员，可按状态筛选）
export const getCommentsByStatus = (status: string, page: number, size: number) => {
  return request.get<any, PaginatedComments>('/comments/admin/list', {
    params: { status, page, size }
  });
};

// 审核评论（更改状态）
export const reviewComment = (id: number, status: 'approved' | 'spam') => {
  return request.patch<any, Comment>(`/comments/${id}/status`, null, { params: { status } });
};

// 删除评论
export const deleteComment = (id: number) => {
  return request.delete(`/comments/${id}`);
};



export interface Comment {
  id: number;
  user_id: number;
  user_name: string;
  target_type: 'post' | 'music' | 'gallery';
  target_id: number;
  content: string;
  sentiment: 'positive' | 'neutral' | 'negative';
  status: 'pending' | 'approved' | 'spam';
  created_at: string;
  updated_at?: string;
}

// 获取某个目标的所有已审核评论（分页）
export const getTargetComments = (targetType: string, targetId: number, page: number, size: number) => {
  return request.get<any, { items: Comment[]; total: number }>('/comments/', {
    params: { target_type: targetType, target_id: targetId, page, size }
  });
};

// 发表评论
export const createComment = (data: { target_type: string; target_id: number; content: string }) => {
  return request.post<any, Comment>('/comments/', data);
};