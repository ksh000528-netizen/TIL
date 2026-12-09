import { createRouter, createWebHistory } from 'vue-router'
import ArticleView from '@/views/ArticleView.vue'
import DetailView from '@/views/DetailView.vue'
import CreateView from '@/views/CreateView.vue'
// router/index.js
import { useAccountStore } from '@/stores/accounts'
import SignUpView from '@/views/SignUpView.vue'
import LogInView from '@/views/LogInView.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'ArticleView',
      component: ArticleView
    },
    {
      path: '/articles/:id',
      name: 'DetailView',
      component: DetailView
    },
    {
      path: '/create',
      name: 'CreateView',
      component: CreateView
    },
    {
      path: '/signup',
      name: 'SignUpView',
      component: SignUpView
    },
    {
      path: '/login',
      name: 'LogInView',
      component: LogInView,
    }
  ]
})

router.beforeEach((to, from) => {
  const accountStore = useAccountStore()
  
  // 로그인하지 않았는데 게시글 목록으로 가려고 하면
  if (to.name === 'ArticleView' && !accountStore.isLogin) {
    window.alert('로그인이 필요합니다.')
    return { name: 'LogInView' }
  }

  // 이미 로그인했는데 회원가입, 로그인 페이지로 가려고 하면
  if ((to.name === "SignUpView" || to.name === "LogInView") && accountStore.isLogin) {
    window.alert('이미 로그인 되어 있습니다.')
    return { name: 'ArticleView'}
  }
})

export default router
