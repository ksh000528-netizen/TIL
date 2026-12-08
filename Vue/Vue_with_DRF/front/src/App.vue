<script setup>
import { RouterLink, RouterView } from 'vue-router'
</script>

<template>
  <header>
      <nav>
        <RouterLink to="{name: 'ArticleView'}">Articles</RouterLink>
      </nav>
  </header>
  <RouterView />
</template>
