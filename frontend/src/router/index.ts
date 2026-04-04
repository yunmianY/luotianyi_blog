import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import { useUserStore } from '@/stores/user';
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
  // 只有后台路由才需要登录验证
  if (to.path.startsWith('/admin') && to.path !== '/admin/login' && !userStore.isAuthenticated()) {
    next('/admin/login');
  } else {
    next();
  }
});

export default router;