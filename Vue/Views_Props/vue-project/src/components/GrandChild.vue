<script setup>
const props=defineProps({
    nameProp:String,
    ageProp: Number,
});

const emit = defineEmits(["changeAge"]);

function changeAge(newAge) {
    emit("changeAge", newAge);
}
</script>

<template>
    <h3>GrandChild</h3>
    <div>{{ nameProp }}</div>
    <button @click="changeAge(1)">한살로 돌아가자</button>
</template>