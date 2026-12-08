<script setup>
import { onMounted  } from 'vue'
import { RouterLink } from 'vue-router'
import { useArticleStore } from '@/stores/articles'
import ArticleList from '@/components/ArticleList.vue'

const store = useArticleStore()

onMounted(() => {
    store.getArticles()
})
</script>

<template>
    <div>
        <h1>Article Page</h1>
        <RouterLink :to="{ name: 'CreateView' }">[CREATE]</RouterLink>
        <hr>
        <ArticleList/>
    </div>
</template>