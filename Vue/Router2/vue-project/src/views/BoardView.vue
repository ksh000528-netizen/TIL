<script setup>
import { onBeforeRouteLeave } from 'vue-router';

onBeforeRouteLeave((to, from, next) => {
    const ask = window.confirm("정말 떠나실 건가요?");
    if (ask) {
        next();  // 사용자가 "확인"을 누르면 이동
    } else {
        next(false); // 사용자가 "취소"를 누르면 이동하지 않음
    }
})
</script>

<template>
    <div>
        <h1>Board</h1>
    </div>
</template>

<style lang="scss" scoped>

</style>