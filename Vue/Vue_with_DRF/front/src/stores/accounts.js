import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import { useRouter } from 'vue-router'
import axios from 'axios'

export const useAccountStore = defineStore('account', () => {
    const API_URL = 'http://127.0.0.1:8000'
    const token = ref(null)
    const router = useRouter()

    const signUp = function (payload) {
        const { username, password1, password2, age } = payload
    axios({
        method: 'post',
        url: `${API_URL}/accounts/signup/`,
        data: {
            username, password1, password2, age
        }
    })
        .then(res => {
            console.log('회원가입이 완료되었습니다.')
        })
        .catch(err => console.log(err))
    }
    const logIn = function (payload) {
        const { username, password } = payload
        
        axios({
            method: 'post',
            url: `${API_URL}/accounts/login/`,
            data: {
                username, password
            }
        })
            .then(res => {
                token.value = res.data.key
                router.push({ name: 'ArticleView' })
            })
            .catch(err => console.log(err))
    }
        const logOut = function () {
        axios({
            method: 'post',
            url: `${API_URL}/accounts/logout/`,
            headers: {
                Authorization: `Token ${token.value}`
            }
        })
        .then(res => {
            token.value = null
            router.push({ name: 'LogInView' })
        })
        .catch(err => console.log(err))
    }
    const isLogin = computed(() => {
        return token.value ? true : false
    })
        return { signUp, logIn, logOut, token, isLogin }
}, {persist: true })