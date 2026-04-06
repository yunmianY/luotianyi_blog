import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import { useUserStore } from '@/stores/user';
import { ElMessage } from 'element-plus';
import FrontLayout from '@/components/layout/FrontLayout.vue';

const routes: RouteRecordRaw[] = [

  {
    path: '/',
    component: FrontLayout,
    children: [
      { path: '', name: 'Home', component: () => import('@/views/front/HomePage.vue') },
      { path: 'post/:slug', name: 'PostDetail', component: () => import('@/views/front/PostDetail.vue') },
      {
        path: 'login',
        name: 'FrontLogin',
        component: () => import('@/views/front/Login.vue'),
        meta: { requiresAuth: false },
      },
      {
        path: 'register',
        name: 'FrontRegister',
        component: () => import('@/views/front/Register.vue'),
        meta: { requiresAuth: false },
      },
      { path: 'music', name: 'MusicList', component: () => import('@/views/front/MusicList.vue') },
      { path: 'music/:slug', name: 'MusicDetail', component: () => import('@/views/front/MusicDetail.vue') },
      { path: 'gallery', name: 'Gallery', component: () => import('@/views/front/GalleryPage.vue') }, 
      { path: 'profile', name: 'Profile', component: () => import('@/views/front/ProfilePage.vue') }, 
      
    ],
  },
  {
    path: '/admin/login',
    name: 'Login',
    component: () => import('@/views/login/Login.vue'),
    meta: { requiresAuth: false },
  },
  {
    path: '/admin',
    component: () => import('@/components/layout/AdminLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: 'dashboard' },
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/admin/Dashboard.vue') },
      { path: 'posts', name: 'PostManage', component: () => import('@/views/admin/PostManage.vue') },
      { path: 'posts/create', name: 'PostCreate', component: () => import('@/views/admin/PostEditor.vue') },
      { path: 'posts/edit/:id', name: 'PostEdit', component: () => import('@/views/admin/PostEditor.vue') },
      { path: 'tags', name: 'TagManage', component: () => import('@/views/admin/TagManage.vue') }, 
      { path: 'comments', name: 'CommentManage', component: () => import('@/views/admin/CommentManage.vue') }, 
      { path: 'music', name: 'MusicManage', component: () => import('@/views/admin/MusicManage.vue') },
      { path: 'music/create', name: 'MusicCreate', component: () => import('@/views/admin/MusicEditor.vue') },
      { path: 'music/edit/:id', name: 'MusicEdit', component: () => import('@/views/admin/MusicEditor.vue') },
      {
        path: 'gallery',
        name: 'GalleryManage',
        component: () => import('@/views/admin/GalleryManage.vue'),
        meta: { title: '图库管理' }
      },
      { path: 'users', name: 'UserManage', component: () => import('@/views/admin/UserManage.vue') },
      { path: 'users/create', name: 'UserCreate', component: () => import('@/views/admin/UserEditor.vue') },
      { path: 'users/edit/:id', name: 'UserEdit', component: () => import('@/views/admin/UserEditor.vue') },
      { path: 'background', name: 'BackgroundManage', component: () => import('@/views/admin/BackgroundManage.vue') },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/admin' },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, _from, next) => {
  const userStore = useUserStore();
  // 后台路由需要登录并且是管理员角色
  if (to.path.startsWith('/admin') && to.path !== '/admin/login') {
    if (!userStore.isAuthenticated()) {
      next('/admin/login');
    } else if (userStore.role !== 'admin') {
      ElMessage.error('只有管理员可以访问后台');
      next('/');
    } else {
      next();
    }
  } else if (to.path === '/profile' && !userStore.isAuthenticated()) {
    next('/login');
  } else {
    next();
  }
});

export default router;