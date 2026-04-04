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