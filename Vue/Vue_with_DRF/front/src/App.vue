<script setup>
import { RouterLink, RouterView } from 'vue-router'
import { useAccountStore } from '@/stores/accounts'

const accountStore = useAccountStore()

const logOut = function () {
  accountStore.logOut()
}
</script>

<template>
  <header>
      <nav>
        <RouterLink :to="{name: 'ArticleView'}">Articles</RouterLink>
        <RouterLink :to="{ name: 'SignUpView' }">SignUpPage</RouterLink>
        <RouterLink :to="{ name: 'LogInView'}">LogInPage</RouterLink>
        <form @submit.prevent="logOut">
          <input type="submit" value="Logout">
        </form>
      </nav>
  </header>
  <RouterView />
</template>
