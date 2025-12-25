<template>
  <div>
    <v-app-bar elevation="1" title="Panel">
      <template #append>
        <v-btn variant="text" to="/" v-if="isAuthed">Заявки</v-btn>
        <v-btn variant="text" to="/feedback" v-if="isAuthed">Обратная связь</v-btn>
        <v-btn variant="text" to="/stats" v-if="isAuthed && canSeeStats">Статистика</v-btn>
        <v-btn variant="text" to="/users" v-if="isAuthed && canSeeUsers">Пользователи</v-btn>
        <v-btn variant="text" @click="logout" v-if="isAuthed">Выход</v-btn>
      </template>
    </v-app-bar>

    <v-main>
      <v-container class="py-6">
        <slot />
      </v-container>
    </v-main>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { clearAuth, getStoredUser, refreshUser } from '../auth'

const router = useRouter()
const isAuthed = computed(() => !!localStorage.getItem('token'))

const me = ref(getStoredUser())

const canSeeStats = computed(() => {
  const role = me.value?.role
  return ['admin', 'manager', 'quality_manager', 'operator'].includes(role)
})

const canSeeUsers = computed(() => {
  const role = me.value?.role
  return ['admin', 'manager', 'quality_manager'].includes(role)
})

onMounted(async () => {
  if (!isAuthed.value) return
  if (!me.value) {
    try {
      me.value = await refreshUser()
    } catch {
      // токен протух — выкидываем
      clearAuth()
      router.push('/login')
    }
  }
})

function logout() {
  clearAuth()
  router.push('/login')
}
</script>
