import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
  { path: '/', name: 'Home', component: () => import('../views/Home.vue'), meta: { auth: true } },
  { path: '/explore', name: 'Explore', component: () => import('../views/Explore.vue'), meta: { auth: true } },
  { path: '/messages', name: 'Messages', component: () => import('../views/Messages.vue'), meta: { auth: true } },
  { path: '/profile', name: 'Profile', component: () => import('../views/Profile.vue'), meta: { auth: true } },
  { path: '/settings', name: 'Settings', component: () => import('../views/Settings.vue'), meta: { auth: true } },
  { path: '/admin', name: 'Admin', component: () => import('../views/Admin.vue'), meta: { auth: true, admin: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')

  // 未登录只能去登录页
  if (to.meta.auth && !token) return next('/login')

  // 已登录去登录页 → 根据角色跳转
  if (to.path === '/login' && token) {
    return next(role === 'admin' ? '/admin' : '/')
  }

  // 管理员只能访问 /admin
  if (role === 'admin' && !to.meta.admin && to.path !== '/login') {
    return next('/admin')
  }

  // 普通用户不能访问 /admin
  if (role === 'user' && to.meta.admin) {
    return next('/')
  }

  next()
})

export default router
