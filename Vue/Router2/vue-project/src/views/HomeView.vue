<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

function goToBoard() {
  router.push({ name: "board" });
}
</script>

<template>
  <div>
    <h1>Home</h1>
    <button @click="goToBoard">게시판으로 가자</button>
  </div>
</template>