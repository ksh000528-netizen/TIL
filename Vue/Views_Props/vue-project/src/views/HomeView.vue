<script setup>
    import { ref } from "vue";
    import HomeChild from "@/components/HomeChild.vue";

    const name = ref("ssafy");
    const age = ref(10);

    function changeName(newName) {
        name.value = newName;
    }

    function changeAge(newAge) {
        age.value = newAge;
    }
</script>

<template>
    <h1>Home</h1>
    <div>{{ name }}</div>
    <div>{{ age }}</div>
    <!-- 자식에게 전달 -->
    <HomeChild 
        :nameProp="name" 
        :ageProp="age"
        @emit-test="changeName"
        @change-age="changeAge"
    />
</template>