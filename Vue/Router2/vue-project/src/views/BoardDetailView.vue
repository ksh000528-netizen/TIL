<script setup>
import { ref } from "vue"; //watch추가
import { useRoute, onBeforeRouteUpdate } from "vue-router";

const route = useRoute();
const num = ref(route.params.id);

onBeforeRouteUpdate((to, from, next) => {
    num.value = to.params.id;
    next();
})
</script>

<template>
    <div>
    <h1>여기는 {{ num }}번 글의 상세 페이지 입니다.</h1>
    
    <RouterLink :to="{ name: 'over-thirty' }">30세 이상</RouterLink>
    <hr>
    <RouterLink :to="{ name: 'under-thirty' }">30세 미만</RouterLink>
    <hr>
    <RouterView />
    </div>
</template>