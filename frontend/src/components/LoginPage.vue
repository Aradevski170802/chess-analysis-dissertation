<template>
    <div class="login-container">
        <div class="login-card">
            <h1>♟️ Chess Analysis</h1>
            <p>Login with Chess.com</p>

            <form @submit.prevent="handleLogin">
                <input v-model="username" type="text" placeholder="Chess.com username" required />
                <button :disabled="loading">
                    {{ loading ? 'Logging in...' : 'Login' }}
                </button>
            </form>

            <div v-if="error" class="error">❌ {{ error }}</div>
            <div v-if="success" class="success">✅ {{ success }}</div>
        </div>
    </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const username = ref('')
const loading = ref(false)
const error = ref('')
const success = ref('')

const API_URL = 'http://localhost:8000/api'

const handleLogin = async () => {
    loading.value = true
    error.value = ''
    success.value = ''

    try {
        const response = await axios.post(
            `${API_URL}/auth/login?username=${username.value}`
        )

        localStorage.setItem('session_token', response.data.session_token)
        localStorage.setItem('username', response.data.username)

        success.value = `Welcome, ${response.data.username}!`

        setTimeout(() => {
            router.push('/dashboard')
        }, 500)

    } catch (err: any) {
        error.value = err.response?.data?.detail || 'Login failed'
    } finally {
        loading.value = false
    }
}
</script>

<style scoped>
.login-container {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
    background: white;
    padding: 40px;
    border-radius: 10px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
    width: 100%;
    max-width: 400px;
    text-align: center;
}

.login-card h1 {
    margin: 0 0 10px 0;
    color: #333;
}

.login-card p {
    color: #666;
    margin: 0 0 30px 0;
}

form {
    display: flex;
    flex-direction: column;
    gap: 15px;
}

input {
    padding: 12px;
    border: 2px solid #e0e0e0;
    border-radius: 6px;
    font-size: 16px;
}

input:focus {
    outline: none;
    border-color: #667eea;
}

button {
    padding: 12px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 6px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
}

button:disabled {
    opacity: 0.7;
    cursor: not-allowed;
}

.error {
    padding: 12px;
    background: #ffebee;
    color: #c62828;
    border-radius: 6px;
    margin-top: 15px;
}

.success {
    padding: 12px;
    background: #e8f5e9;
    color: #2e7d32;
    border-radius: 6px;
    margin-top: 15px;
}
</style>
