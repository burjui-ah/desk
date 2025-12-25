<template>
  <v-card max-width="420" class="mx-auto">
    <v-card-title>Вход</v-card-title>
    <v-card-text>
      <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

      <v-text-field v-model="login" label="Логин" autofocus />
      <v-text-field v-model="password" label="Пароль" type="password" />

      <v-btn block color="primary" :loading="loading" @click="doLogin">Войти</v-btn>

      <div class="text-caption mt-4">
        Тестовый админ: <b>admin</b> / <b>admin123</b>
      </div>
    </v-card-text>
  </v-card>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { refreshUser } from '../auth'

const router = useRouter()
const login = ref('admin')
const password = ref('admin123')
const loading = ref(false)
const error = ref('')

async function doLogin() {
  error.value = ''
  loading.value = true
  try {
    const { data } = await api.post('/auth/login', { login: login.value, password: password.value })
    localStorage.setItem('token', data.access_token)
    await refreshUser()
    router.push('/')
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Ошибка входа'
  } finally {
    loading.value = false
  }
}
</script>
