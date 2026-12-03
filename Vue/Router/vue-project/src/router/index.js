import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import MyView from '@/views/MyView.vue'
import UserView from '@/views/UserView.vue'
import UserProfile from '@/components/UserProfile.vue'
import UserPosts from '@/components/UserPosts.vue'
import LoginView from '@/views/LoginView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/about',
      name: 'about',
      component: () => import('@/views/AboutView.vue'),
    },
    {
      path: '/myview',
      name: 'myview',
      component: MyView,
    },
    {
      path: '/user/:id',
      component: UserView, // 기본 자식 라우트가 있으므로 부모의 name 제거
      children: [
        { path: '', name: 'user', component: UserProfile },
        { path: 'profile', name: 'userProfile', component: UserProfile },
        { path: 'posts', name: 'userPosts', component: UserPosts },
      ],
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      beforeEnter: (to, from) => {
        const isAuthenticated = true
        if (isAuthenticated) {
          console.log('이미 로그인 상태입니다.')
          return { name: 'home' }
        }
      }
    }
  ],
})

// router.beforeEach((to, from) => {
//   // console.log(to, from)
//   const isAuthenticated = false

//   if (!isAuthenticated && to.name !== 'login') {
//     console.log("로그인이 필요합니다.")
//     return { name: 'login'}
//   }
// })

export default router
