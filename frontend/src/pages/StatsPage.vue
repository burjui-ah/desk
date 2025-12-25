<template>
  <div class="d-flex justify-space-between align-center mb-4">
    <div class="text-h6">Статистика</div>
    <v-btn variant="tonal" @click="load" :loading="loading">Рассчитать</v-btn>
  </div>

  <v-card class="mb-4">
    <v-card-text>
      <v-row>
        <v-col cols="12" md="6">
          <v-text-field v-model="dateFrom" label="Дата начала (ISO)" hint="Напр. 2025-01-01T00:00:00" persistent-hint />
        </v-col>
        <v-col cols="12" md="6">
          <v-text-field v-model="dateTo" label="Дата конца (ISO)" hint="Напр. 2025-12-31T23:59:59" persistent-hint />
        </v-col>
      </v-row>
    </v-card-text>
  </v-card>

  <v-row>
    <v-col cols="12" md="4">
      <v-card>
        <v-card-title>Всего заявок</v-card-title>
        <v-card-text class="text-h4">{{ summary?.total_count ?? '-' }}</v-card-text>
      </v-card>
    </v-col>
    <v-col cols="12" md="4">
      <v-card>
        <v-card-title>Выполнено</v-card-title>
        <v-card-text class="text-h4">{{ summary?.completed_count ?? '-' }}</v-card-text>
      </v-card>
    </v-col>
    <v-col cols="12" md="4">
      <v-card>
        <v-card-title>Среднее время (мин)</v-card-title>
        <v-card-text class="text-h4">{{ summary?.avg_repair_time_minutes ?? '-' }}</v-card-text>
      </v-card>
    </v-col>
  </v-row>

  <v-card class="mt-4">
    <v-card-title>Типы неисправностей</v-card-title>
    <v-card-text>
      <v-table>
        <thead><tr><th>Категория</th><th>Кол-во</th></tr></thead>
        <tbody>
          <tr v-for="b in summary?.faults_breakdown || []" :key="b.name">
            <td>{{ b.name }}</td>
            <td>{{ b.count }}</td>
          </tr>
        </tbody>
      </v-table>
    </v-card-text>
  </v-card>

  <v-card class="mt-4">
    <v-card-title>Типы оборудования</v-card-title>
    <v-card-text>
      <v-table>
        <thead><tr><th>Тип</th><th>Кол-во</th></tr></thead>
        <tbody>
          <tr v-for="b in summary?.equipment_type_breakdown || []" :key="b.name">
            <td>{{ b.name }}</td>
            <td>{{ b.count }}</td>
          </tr>
        </tbody>
      </v-table>
    </v-card-text>
  </v-card>

  <v-alert v-if="error" type="error" variant="tonal" class="mt-4">{{ error }}</v-alert>
</template>

<script setup>
import { ref } from 'vue'
import api from '../api'

const loading = ref(false)
const error = ref('')
const summary = ref(null)

const dateFrom = ref('2025-01-01T00:00:00')
const dateTo = ref('2025-12-31T23:59:59')

async function load() {
  error.value = ''
  loading.value = true
  try {
    const { data } = await api.get('/stats/summary', { params: { date_from: dateFrom.value, date_to: dateTo.value } })
    summary.value = data
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Ошибка расчёта'
  } finally {
    loading.value = false
  }
}
</script>
