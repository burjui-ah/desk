<template>
  <v-btn variant="text" to="/" class="mb-4">← Назад</v-btn>

  <v-card class="mb-4" v-if="req">
    <v-card-title class="d-flex justify-space-between align-center">
      <div>Заявка {{ req.request_number }}</div>
      <v-chip size="small" :color="statusColor(req.status)" variant="tonal">{{ statusLabel(req.status) }}</v-chip>
    </v-card-title>
    <v-card-text>
      <v-row>
        <v-col cols="12" md="6">
          <div class="text-caption">Тип оборудования</div>
          <div>{{ req.equipment_type }}</div>
        </v-col>
        <v-col cols="12" md="6">
          <div class="text-caption">Модель</div>
          <div>{{ req.device_model }}</div>
        </v-col>
        <v-col cols="12">
          <div class="text-caption">Описание проблемы</div>
          <div style="white-space: pre-wrap">{{ req.problem_description }}</div>
        </v-col>
        <v-col cols="12" md="6">
          <div class="text-caption">Заказчик</div>
          <div>{{ req.customer_full_name }}</div>
        </v-col>
        <v-col cols="12" md="6">
          <div class="text-caption">Телефон</div>
          <div>{{ req.customer_phone }}</div>
        </v-col>
      </v-row>

      <v-divider class="my-4" />

      <v-row v-if="canAssignMaster">
        <v-col cols="12" md="6">
          <v-select v-model="assignedMaster" :items="masterOptions" label="Назначить мастера" clearable />
        </v-col>
        <v-col cols="12" md="4" class="d-flex align-end">
          <v-btn variant="tonal" @click="applyAssignment" :loading="savingAssign">Назначить</v-btn>
        </v-col>
      </v-row>

      <v-row v-if="canAssignMaster" class="mt-1">
        <v-col cols="12" md="6">
          <v-text-field v-model="extendDeadlineIso" label="Продлить срок (ISO)" hint="Напр. 2025-12-31T23:59:59" persistent-hint />
        </v-col>
        <v-col cols="12" md="4" class="d-flex align-end">
          <v-btn variant="tonal" @click="applyExtend" :loading="savingExtend">Продлить</v-btn>
        </v-col>
      </v-row>

      <v-row v-if="canChangeStatus">
        <v-col cols="12" md="4">
          <v-select v-model="newStatus" :items="statuses" label="Изменить статус" />
        </v-col>
        <v-col cols="12" md="4" class="d-flex align-end">
          <v-btn variant="tonal" @click="applyStatus" :loading="savingStatus">Применить</v-btn>
        </v-col>
      </v-row>

    </v-card-text>
  </v-card>

  <v-card class="mb-4">
    <v-card-title>Комментарии</v-card-title>
    <v-card-text>
      <v-alert v-if="commentError" type="error" variant="tonal" class="mb-3">{{ commentError }}</v-alert>

      <v-list v-if="comments.length">
        <v-list-item v-for="c in comments" :key="c.id">
          <v-list-item-title style="white-space: pre-wrap">{{ c.comment_text }}</v-list-item-title>
          <v-list-item-subtitle>{{ c.created_at }}</v-list-item-subtitle>
        </v-list-item>
      </v-list>

      <v-textarea v-model="commentText" label="Новый комментарий" rows="2" />
      <v-btn color="primary" class="mt-2" :loading="savingComment" @click="addComment">Добавить</v-btn>
    </v-card-text>
  </v-card>

  <v-card>
    <v-card-title>Комплектующие</v-card-title>
    <v-card-text>
      <v-alert v-if="partError" type="error" variant="tonal" class="mb-3">{{ partError }}</v-alert>

      <v-data-table :items="parts" :headers="partHeaders" item-key="id" class="mb-4" />

      <div class="text-subtitle-2 mb-2">Добавить комплектующую</div>
      <v-row>
        <v-col cols="12" md="6"><v-text-field v-model="partForm.part_name" label="Название" /></v-col>
        <v-col cols="12" md="2"><v-text-field v-model.number="partForm.quantity" label="Кол-во" type="number" /></v-col>
        <v-col cols="12" md="4" class="d-flex align-end">
          <v-btn color="primary" :loading="savingPart" @click="addPart">Добавить</v-btn>
        </v-col>
      </v-row>
    </v-card-text>
  </v-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import { getStoredUser, refreshUser } from '../auth'

const route = useRoute()
const id = route.params.id

const req = ref(null)
const comments = ref([])
const parts = ref([])

const me = ref(getStoredUser())
const canChangeStatus = ref(false)
const canAssignMaster = ref(false)
const masterOptions = ref([])
const assignedMaster = ref(null)

const extendDeadlineIso = ref('')

const statuses = [
  { title: 'Открыта', value: 'open' },
  { title: 'В ремонте', value: 'in_repair' },
  { title: 'Ожидание комплектующих', value: 'waiting_parts' },
  { title: 'Завершена', value: 'done' },
]

function statusLabel(s) {
  return statuses.find(x => x.value === s)?.title || s
}
function statusColor(s) {
  if (s === 'done') return 'green'
  if (s === 'in_repair') return 'blue'
  if (s === 'waiting_parts') return 'orange'
  return 'grey'
}

async function loadAll() {
  if (!me.value) me.value = await refreshUser()
  canChangeStatus.value = ['admin','manager','quality_manager','master'].includes(me.value?.role)
  canAssignMaster.value = ['admin','manager','quality_manager'].includes(me.value?.role)

  const r = await api.get(`/requests/${id}`)
  req.value = r.data
  newStatus.value = req.value.status
  assignedMaster.value = req.value.responsible_user_id
  extendDeadlineIso.value = (req.value.extended_due_at || req.value.due_at || '')
  extendDeadlineIso.value = req.value.extended_due_at || ''

  if (canAssignMaster.value) {
    const { data: users } = await api.get('/users')
    masterOptions.value = users
      .filter(u => u.role === 'master')
      .map(u => ({ title: `${u.full_name} (${u.login})`, value: u.id }))
  }

  const c = await api.get(`/requests/${id}/comments`)
  comments.value = c.data

  const p = await api.get(`/requests/${id}/spare-parts`)
  parts.value = p.data
}

const newStatus = ref('open')
const savingStatus = ref(false)
async function applyStatus() {
  savingStatus.value = true
  try {
    const { data } = await api.patch(`/requests/${id}/status`, null, { params: { status: newStatus.value } })
    req.value = data
  } finally {
    savingStatus.value = false
  }
}

// Assignment
const savingAssign = ref(false)
async function applyAssignment() {
  if (!canAssignMaster.value) return
  savingAssign.value = true
  try {
    const { data } = await api.patch(`/requests/${id}/assign`, null, { params: { responsible_user_id: assignedMaster.value } })
    req.value = data
  } finally {
    savingAssign.value = false
  }
}

// Deadline extension
const savingExtend = ref(false)
async function applyExtend() {
  if (!canAssignMaster.value) return
  if (!extendDeadlineIso.value) return
  savingExtend.value = true
  try {
    const { data } = await api.patch(`/requests/${id}/extend-deadline`, null, {
      params: { extended_due_at: extendDeadlineIso.value },
    })
    req.value = data
  } finally {
    savingExtend.value = false
  }
}


// Comments
const commentText = ref('')
const savingComment = ref(false)
const commentError = ref('')
async function addComment() {
  commentError.value = ''
  savingComment.value = true
  try {
    await api.post(`/requests/${id}/comments`, { comment_text: commentText.value })
    commentText.value = ''
    await loadAll()
  } catch (e) {
    commentError.value = e?.response?.data?.detail || 'Ошибка'
  } finally {
    savingComment.value = false
  }
}

// Parts
const partHeaders = [
  { title: 'Название', key: 'part_name' },
  { title: 'Кол-во', key: 'quantity' },
  { title: 'Заказано', key: 'ordered_at' },
  { title: 'Получено', key: 'received_at' },
]
const partForm = ref({ part_name: '', quantity: 1 })
const savingPart = ref(false)
const partError = ref('')
async function addPart() {
  partError.value = ''
  savingPart.value = true
  try {
    await api.post(`/requests/${id}/spare-parts`, { ...partForm.value })
    partForm.value = { part_name: '', quantity: 1 }
    await loadAll()
  } catch (e) {
    partError.value = e?.response?.data?.detail || 'Ошибка'
  } finally {
    savingPart.value = false
  }
}

onMounted(loadAll)
</script>
