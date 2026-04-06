import request from './request';

export interface LoginParams {
  username: string;
  password: string;
}

export interface RegisterParams {
  username: string;
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

// 用户管理相关接口
export interface User {
  id: number;
  username: string;
  email: string;
  avatar_url: string | null;
  role: string;
  created_at: string;
}

export interface UserCreate {
  username: string;
  email: string;
  password: string;
  role: string;
}

export interface UserUpdate {
  email?: string;
  password?: string;
  role?: string;
  status?: string;
}

export interface UserStatusUpdate {
  status: string;
}

export const login = (data: LoginParams) => {
  return request.post<any, TokenResponse>('/auth/login', data);
};

export const register = (data: RegisterParams) => {
  return request.post<any, TokenResponse>('/auth/register', data);
};

export const refreshToken = (refresh_token: string) => {
  return request.post<any, TokenResponse>('/auth/refresh', { refresh_token });
};

export const logout = (refresh_token: string) => {
  return request.post('/auth/logout', { refresh_token });
};

// 用户管理相关方法
export const getUsers = (page: number, size: number) => {
  return request.get<any, User[]>('/auth/users', { params: { page, size } });
};

export const getUserById = (id: number) => {
  return request.get<any, User>(`/auth/users/${id}`);
};

export const createUser = (data: UserCreate) => {
  return request.post<any, User>('/auth/users', data);
};

export const updateUser = (id: number, data: UserUpdate) => {
  return request.put<any, User>(`/auth/users/${id}`, data);
};

export const deleteUser = (id: number) => {
  return request.delete(`/auth/users/${id}`);
};

export const updateUserStatus = (id: number, status: string) => {
  return request.patch(`/auth/users/${id}/status`, { status });
};

// 头像上传
export const uploadAvatar = (formData: FormData) => {
  return request.post<any, { avatar_url: string }>('/auth/avatar', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
};