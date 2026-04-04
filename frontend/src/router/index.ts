import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import { useUserStore } from '@/stores/user';

const routes: RouteRecordRaw[] = [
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
  const requiresAuth = to.meta.requiresAuth !== false;
  if (requiresAuth && !userStore.isAuthenticated()) {
    next('/admin/login');
  } else {
    next();
  }
});

export default router;