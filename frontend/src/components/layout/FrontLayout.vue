<template>
  <div class="front-layout">
    <header class="header">
      <div class="container">
        <div class="logo">
          <router-link to="/">天依云间</router-link>
        </div>
        <nav class="nav">
          <router-link to="/" :class="{ active: isActive('/') }">首页</router-link>
          <router-link to="/music" :class="{ active: isActive('/music') }">音乐</router-link>
          <router-link to="/gallery" :class="{ active: isActive('/gallery') }">图库</router-link>
        </nav>
        <div class="user-area">
          <template v-if="userStore.isAuthenticated()">
            <el-avatar :size="32" :src="userStore.avatar" class="header-avatar">
              {{ userStore.username.charAt(0).toUpperCase() }}
            </el-avatar>
            <el-button link @click="goProfile">个人中心</el-button>
            <el-button link @click="logout">退出</el-button>
          </template>
          <template v-else>
            <el-button link @click="goLogin">登录</el-button>
            <el-button link @click="goRegister">注册</el-button>
          </template>
        </div>
      </div>
    </header>
    <main class="main" :style="backgroundStyle">
      <div class="container">
        <router-view />
      </div>
    </main>
    <footer class="footer">
      <div class="container">
        <p>&copy; 2026 天依云间 | 洛天依主题博客</p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { useRouter, useRoute } from 'vue-router';
import { onMounted, ref, watch } from 'vue';
import { useUserStore } from '@/stores/user';
import { ElMessage } from 'element-plus';

const router = useRouter();
const route = useRoute();
const userStore = useUserStore();

// 背景样式
const backgroundStyle = ref({
  backgroundImage: '',
  backgroundRepeat: 'no-repeat',
  backgroundPosition: 'center',
  backgroundSize: 'cover',
  backgroundAttachment: 'fixed',
  backgroundColor: '#f5f5f5'
});

// 加载背景设置
const loadBackgroundSettings = () => {
  try {
    const savedSettings = localStorage.getItem('backgroundSettings');
    if (savedSettings) {
      const settings = JSON.parse(savedSettings);
      backgroundStyle.value = {
        backgroundImage: settings.image_url ? `url(${settings.image_url})` : '',
        backgroundRepeat: settings.background_repeat || 'no-repeat',
        backgroundPosition: settings.background_position || 'center',
        backgroundSize: settings.background_size || 'cover',
        backgroundAttachment: settings.background_attachment || 'fixed',
        backgroundColor: settings.background_color || '#f5f5f5'
      };
    }
  } catch (error) {
    console.error('加载背景设置失败:', error);
  }
};

// 判断当前路由是否是某个路径
const isActive = (path: string) => {
  if (path === '/') {
    return route.path === '/';
  }
  return route.path.startsWith(path);
};

const logout = () => {
  userStore.logout();
  ElMessage.success('已退出');
  router.push('/');
};

const goLogin = () => router.push('/login');
const goRegister = () => router.push('/register');
const goProfile = () => router.push('/profile');

// 生命周期
onMounted(() => {
  loadBackgroundSettings();
  // 监听背景更新事件
  window.addEventListener('backgroundUpdated', (event: any) => {
    const settings = event.detail;
    backgroundStyle.value = {
      backgroundImage: settings.image_url ? `url(${settings.image_url})` : '',
      backgroundRepeat: settings.background_repeat || 'no-repeat',
      backgroundPosition: settings.background_position || 'center',
      backgroundSize: settings.background_size || 'cover',
      backgroundAttachment: settings.background_attachment || 'fixed',
      backgroundColor: settings.background_color || '#f5f5f5'
    };
  });
});
</script>

<style scoped>
.front-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.container {
  width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}
.header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}
.header .container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 60px;
}
.logo a {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
  text-decoration: none;
}
.nav a {
  margin: 0 15px;
  color: #333;
  text-decoration: none;
}
.nav a.active {
  color: #409eff;
}
.user-area {
  display: flex;
  gap: 10px;
  align-items: center;
}

.header-avatar {
  cursor: pointer;
  border: 2px solid #409eff;
  transition: all 0.3s ease;
}

.header-avatar:hover {
  transform: scale(1.1);
}
.main {
  flex: 1;
  padding: 30px 0;
}
.footer {
  background: #f5f5f5;
  text-align: center;
  padding: 20px 0;
  color: #666;
}
.user-name {
  cursor: pointer;
  color: #409eff;
}
.auth-link {
  margin-left: 15px;
  text-decoration: none;
  color: #409eff;
}
.auth-link:hover {
  text-decoration: underline;
}

</style>