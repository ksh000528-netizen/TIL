<script setup>
import { ref } from 'vue'
import { useAccountStore } from '@/stores/accounts'

const accountStore = useAccountStore()

const username = ref(null)
const password1 = ref(null)
const password2 = ref(null)
const age = ref(0)

const signUp = function () {
    const payload = {
        username: username.value,
        password1: password1.value,
        password2: password2.value,
        age: age.value,
    }
    accountStore.signUp(payload)
}
</script>

<template>
    <div>
        <h1>SignUp Page</h1>
        <form @submit.prevent="signUp">
        <label for="username">username : </label>
        <input type="text" id="username" v-model.trim="username"><br>
        <label for="password1">password : </label>
        <input type="password" id="password1" v-model.trim="password1"><br>
        <label for="password2">password confirmation : </label>
        <input type="password" id="password2" v-model.trim="password2"><br>
        <label for="age">age :</label>
        <input type="number" id="age" v-model.number="age"><br>
        <input type="submit" value="SignUp">
        </form>
    </div>
</template>