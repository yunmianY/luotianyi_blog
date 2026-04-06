import { defineStore } from 'pinia';
import { ref } from 'vue';
import { login as apiLogin, register as apiRegister, logout as apiLogout,type LoginParams,type RegisterParams } from '@/api/auth';

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('access_token') || '');
  const refreshToken = ref(localStorage.getItem('refresh_token') || '');
  const username = ref(localStorage.getItem('username') || '');
  const role = ref(localStorage.getItem('role') || '');
  // 初始化头像时使用包含用户名的键
  const avatar = ref(username.value ? localStorage.getItem(`avatar_${username.value}`) || '' : '');

  const login = async (params: LoginParams) => {
    const res = await apiLogin(params);
    token.value = res.access_token;
    refreshToken.value = res.refresh_token;
    const payload = JSON.parse(atob(res.access_token.split('.')[1]));
    username.value = payload.username;
    role.value = payload.role;
    // 从 localStorage 读取头像数据，使用包含用户名的键
    const savedAvatar = localStorage.getItem(`avatar_${payload.username}`) || '';
    if (savedAvatar) {
      avatar.value = savedAvatar;
    } else {
      avatar.value = '';
    }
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
    // 从 localStorage 读取头像数据，使用包含用户名的键
    const savedAvatar = localStorage.getItem(`avatar_${payload.username}`) || '';
    if (savedAvatar) {
      avatar.value = savedAvatar;
    } else {
      avatar.value = '';
    }
    localStorage.setItem('access_token', res.access_token);
    localStorage.setItem('refresh_token', res.refresh_token);
    localStorage.setItem('username', payload.username);
    localStorage.setItem('role', payload.role);
  };

  const logout = async () => {
    // 保存 refreshToken 以备调用 API
    const tokenToLogout = refreshToken.value;
    
    // 先立即清除本地状态，让 UI 立即更新
    token.value = '';
    refreshToken.value = '';
    username.value = '';
    role.value = '';
    // 不清空 avatar 和 localStorage 中的 avatar，保留头像数据
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('username');
    localStorage.removeItem('role');
    
    // 异步调用 API 退出，不阻塞 UI
    try {
      if (tokenToLogout) {
        await apiLogout(tokenToLogout);
      }
    } catch (e) {
      console.error('logout error', e);
    }
  };

  const updateAvatar = (avatarUrl: string) => {
    avatar.value = avatarUrl;
    if (username.value) {
      localStorage.setItem(`avatar_${username.value}`, avatarUrl);
    }
  };

  const isAuthenticated = () => !!token.value;

  return { token, refreshToken, username, role, avatar, login, register, logout, updateAvatar, isAuthenticated };
});