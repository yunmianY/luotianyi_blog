import { defineStore } from 'pinia';
import { ref } from 'vue';
import { login as apiLogin, register as apiRegister, logout as apiLogout,type LoginParams,type RegisterParams } from '@/api/auth';

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('access_token') || '');
  const refreshToken = ref(localStorage.getItem('refresh_token') || '');
  const username = ref(localStorage.getItem('username') || '');
  const role = ref(localStorage.getItem('role') || '');

  const login = async (params: LoginParams) => {
    const res = await apiLogin(params);
    token.value = res.access_token;
    refreshToken.value = res.refresh_token;
    const payload = JSON.parse(atob(res.access_token.split('.')[1]));
    username.value = payload.username;
    role.value = payload.role;
    localStorage.setItem('access_token', res.access_token);
    localStorage.setItem('refresh_token', res.refresh_token);
    localStorage.setItem('username', payload.username);
    localStorage.setItem('role', payload.role);
  };

  const register = async (params: RegisterParams) => {
    const res = await apiRegister(params);
    // 注册成功后自动登录，存储 token
    token.value = res.access_token;
    refreshToken.value = res.refresh_token;
    const payload = JSON.parse(atob(res.access_token.split('.')[1]));
    username.value = payload.username;
    role.value = payload.role;
    localStorage.setItem('access_token', res.access_token);
    localStorage.setItem('refresh_token', res.refresh_token);
    localStorage.setItem('username', payload.username);
    localStorage.setItem('role', payload.role);
  };

  const logout = async () => {
    try {
      if (refreshToken.value) {
        await apiLogout(refreshToken.value);
      }
    } catch (e) {
      console.error('logout error', e);
    } finally {
      token.value = '';
      refreshToken.value = '';
      username.value = '';
      role.value = '';
      localStorage.clear();
    }
  };

  const isAuthenticated = () => !!token.value;

  return { token, refreshToken, username, role, login, register, logout, isAuthenticated };
});