<template>
  <div class="d-flex justify-space-between align-center mb-4">
    <div class="text-h6">Заявки</div>
    <v-btn color="primary" @click="openCreate" v-if="canCreate">Добавить</v-btn>
  </div>

  <v-card class="mb-4">
    <v-card-text>
      <v-row>
        <v-col cols="12" md="3">
          <v-text-field v-model="filters.request_number" label="Номер" />
        </v-col>
        <v-col cols="12" md="3">
          <v-select v-model="filters.status" :items="statuses" label="Статус" clearable />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field v-model="filters.equipment_type" label="Тип оборудования" />
        </v-col>
        <v-col cols="12" md="3" class="d-flex align-end">
          <v-btn variant="tonal" @click="load">Поиск</v-btn>
        </v-col>
      </v-row>
    </v-card-text>
  </v-card>

  <v-data-table :items="rows" :headers="headers" item-key="id" @click:row="goDetails">
    <template #item.status="{ item }">
      <v-chip size="small" :color="statusColor(item.status)" variant="tonal">
        {{ statusLabel(item.status) }}
      </v-chip>
    </template>
  </v-data-table>

  <v-dialog v-model="dialog" max-width="720">
    <v-card>
      <v-card-title>Новая заявка</v-card-title>
      <v-card-text>
        <v-alert v-if="formError" type="error" variant="tonal" class="mb-4">{{ formError }}</v-alert>
        <v-row>
          <v-col cols="12" md="4"><v-text-field v-model="form.request_number" label="Номер заявки" /></v-col>
          <v-col cols="12" md="4"><v-text-field v-model="form.equipment_type" label="Тип оборудования" /></v-col>
          <v-col cols="12" md="4"><v-text-field v-model="form.device_model" label="Модель" /></v-col>
          <v-col cols="12"><v-textarea v-model="form.problem_description" label="Описание проблемы" rows="3" /></v-col>
          <v-col cols="12" md="6"><v-text-field v-model="form.customer_full_name" label="ФИО заказчика" /></v-col>
          <v-col cols="12" md="6"><v-text-field v-model="form.customer_phone" label="Телефон" /></v-col>
        </v-row>
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="dialog=false">Отмена</v-btn>
        <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { getStoredUser, refreshUser } from '../auth'

const router = useRouter()

const me = ref(getStoredUser())
const canCreate = ref(false)

const statuses = [
  { title: 'Открыта', value: 'open' },
  { title: 'В ремонте', value: 'in_repair' },
  { title: 'Ожидание комплектующих', value: 'waiting_parts' },
  { title: 'Завершена', value: 'done' },
]

const headers = [
  { title: 'Номер', key: 'request_number' },
  { title: 'Дата', key: 'created_at' },
  { title: 'Тип', key: 'equipment_type' },
  { title: 'Модель', key: 'device_model' },
  { title: 'Статус', key: 'status' },
]

const rows = ref([])
const filters = ref({ request_number: '', status: null, equipment_type: '' })

function statusLabel(s) {
  return statuses.find(x => x.value === s)?.title || s
}
function statusColor(s) {
  if (s === 'done') return 'green'
  if (s === 'in_repair') return 'blue'
  if (s === 'waiting_parts') return 'orange'
  return 'grey'
}

async function load() {
  const params = {}
  if (filters.value.request_number) params.request_number = filters.value.request_number
  if (filters.value.status) params.status = filters.value.status
  if (filters.value.equipment_type) params.equipment_type = filters.value.equipment_type
  const { data } = await api.get('/requests', { params })
  rows.value = data
}

function goDetails(_, row) {
  router.push(`/requests/${row.item.id}`)
}

// Create dialog
const dialog = ref(false)
const saving = ref(false)
const formError = ref('')
const form = ref({
  request_number: '',
  equipment_type: '',
  device_model: '',
  problem_description: '',
  customer_full_name: '',
  customer_phone: '',
  status: 'open',
})

function openCreate() {
  formError.value = ''
  dialog.value = true
}

async function save() {
  formError.value = ''
  saving.value = true
  try {
    const { data } = await api.post('/requests', form.value)
    dialog.value = false
    await load()
    router.push(`/requests/${data.id}`)
  } catch (e) {
    formError.value = e?.response?.data?.detail || 'Ошибка сохранения'
  } finally {
    saving.value = false
  }
}

onMounted(load)

onMounted(async () => {
  if (!me.value) me.value = await refreshUser()
  canCreate.value = ['admin','manager','operator','customer'].includes(me.value?.role)
})
</script>
