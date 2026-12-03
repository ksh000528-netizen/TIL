<script setup>
    import GrandChild from './GrandChild.vue';

    const props = defineProps({
        nameProp: String,
        ageProp: Number,
    });

    const emit = defineEmits(["emitTest", "changeAge"]);

    function changeName() {
        emit("emitTest", "짜잔"); //부모에게 이벤트 전달 요청!
    }
</script>

<template>
    <h2>Child</h2>
    <div>{{ nameProp }}</div>
    <div>{{ ageProp }}</div>
    <button @click="changeName">부모에게 요청하기</button>
    <GrandChild 
        :name-prop="nameProp" 
        :age-prop="ageProp"
        @change-age="emit('changeAge', $event)"/>
</template>