<template>
  <div class="d-flex justify-space-between align-center mb-4">
    <div class="text-h6">QR-код обратной связи</div>
    <v-btn variant="tonal" :loading="loading" @click="load">Обновить</v-btn>
  </div>

  <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

  <v-card v-if="qr">
    <v-card-title>Опрос качества</v-card-title>
    <v-card-text>
      <div class="mb-3">
        Ссылка: <a :href="qr.form_url" target="_blank" rel="noreferrer">{{ qr.form_url }}</a>
      </div>
      <v-img :src="imgSrc" max-width="360" class="rounded" />
      <div class="text-caption mt-2">Отсканируйте QR, чтобы открыть Google Forms.</div>
    </v-card-text>
  </v-card>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../api'

const loading = ref(false)
const error = ref('')
const qr = ref(null)

const imgSrc = computed(() => {
  if (!qr.value?.png_base64) return ''
  return `data:image/png;base64,${qr.value.png_base64}`
})

async function load() {
  error.value = ''
  loading.value = true
  try {
    const { data } = await api.get('/feedback/qr')
    qr.value = data
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Ошибка'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
