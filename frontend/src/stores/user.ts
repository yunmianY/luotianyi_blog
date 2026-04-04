import { defineStore } from 'pinia';
import { ref } from 'vue';
import { login as apiLogin, type LoginParams } from '@/api/auth';

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('access_token') || '');
  const username = ref(localStorage.getItem('username') || '');

  const login = async (params: LoginParams) => {
    const res = await apiLogin(params);
    token.value = res.access_token;
    const payload = JSON.parse(atob(res.access_token.split('.')[1]));
    username.value = payload.username;
    localStorage.setItem('access_token', res.access_token);
    localStorage.setItem('refresh_token', res.refresh_token);
    localStorage.setItem('username', payload.username);
  };

  const logout = () => {
    token.value = '';
    username.value = '';
    localStorage.clear();
  };

  const isAuthenticated = () => !!token.value;

  return { token, username, login, logout, isAuthenticated };
});