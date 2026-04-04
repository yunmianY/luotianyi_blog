import request from './request';

export interface LoginParams {
  username: string;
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