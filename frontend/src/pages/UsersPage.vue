<template>
  <div class="d-flex justify-space-between align-center mb-4">
    <div class="text-h6">Пользователи</div>
    <v-btn color="primary" @click="openCreate" v-if="canCreate">Создать</v-btn>
  </div>

  <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

  <v-data-table :headers="headers" :items="rows" item-key="id" @click:row="openEdit">
    <template #item.role="{ item }">
      <v-chip size="small" variant="tonal">{{ roleLabel(item.role) }}</v-chip>
    </template>
    <template #item.actions="{ item }">
      <v-btn icon="mdi-pencil" variant="text" @click.stop="openEdit(null, { item })" />
      <v-btn icon="mdi-delete" variant="text" v-if="canDelete" @click.stop="askDelete(item)" />
    </template>
  </v-data-table>

  <!-- Create/Edit dialog -->
  <v-dialog v-model="dialog" max-width="620">
    <v-card>
      <v-card-title>{{ editing ? 'Редактирование' : 'Новый пользователь' }}</v-card-title>
      <v-card-text>
        <v-alert v-if="formError" type="error" variant="tonal" class="mb-4">{{ formError }}</v-alert>

        <v-row>
          <v-col cols="12"><v-text-field v-model="form.full_name" label="ФИО" /></v-col>
          <v-col cols="12" md="6"><v-text-field v-model="form.login" label="Логин" /></v-col>
          <v-col cols="12" md="6"><v-select v-model="form.role" :items="roles" label="Роль" /></v-col>
          <v-col cols="12"><v-text-field v-model="form.password" label="Пароль" type="password" :hint="editing ? 'Оставьте пустым, чтобы не менять' : ''" persistent-hint /></v-col>
        </v-row>
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="dialog=false">Отмена</v-btn>
        <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>

  <!-- Delete confirm -->
  <v-dialog v-model="delDialog" max-width="420">
    <v-card>
      <v-card-title>Удалить пользователя?</v-card-title>
      <v-card-text>
        {{ delTarget?.full_name }} ({{ delTarget?.login }})
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="delDialog=false">Отмена</v-btn>
        <v-btn color="error" :loading="deleting" @click="doDelete">Удалить</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../api'
import { getStoredUser, refreshUser } from '../auth'

const me = ref(getStoredUser())

const canCreate = computed(() => ['admin', 'manager'].includes(me.value?.role))
const canDelete = computed(() => ['admin', 'manager'].includes(me.value?.role))

const headers = [
  { title: 'ФИО', key: 'full_name' },
  { title: 'Логин', key: 'login' },
  { title: 'Роль', key: 'role' },
  { title: '', key: 'actions', sortable: false },
]

const roles = [
  { title: 'Заказчик', value: 'customer' },
  { title: 'Оператор', value: 'operator' },
  { title: 'Мастер', value: 'master' },
  { title: 'Менеджер по качеству', value: 'quality_manager' },
  { title: 'Менеджер', value: 'manager' },
  { title: 'Админ', value: 'admin' },
]

function roleLabel(v) {
  return roles.find(r => r.value === v)?.title || v
}

const rows = ref([])
const error = ref('')

async function load() {
  error.value = ''
  try {
    const { data } = await api.get('/users')
    rows.value = data
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Ошибка'
  }
}

// dialog
const dialog = ref(false)
const editing = ref(false)
const saving = ref(false)
const formError = ref('')
const form = ref({ id: null, full_name: '', login: '', password: '', role: 'customer' })

function openCreate() {
  formError.value = ''
  editing.value = false
  form.value = { id: null, full_name: '', login: '', password: '', role: 'customer' }
  dialog.value = true
}

function openEdit(_, row) {
  const u = row?.item
  if (!u) return
  formError.value = ''
  editing.value = true
  form.value = { id: u.id, full_name: u.full_name, login: u.login, password: '', role: u.role }
  dialog.value = true
}

async function save() {
  formError.value = ''
  saving.value = true
  try {
    if (editing.value) {
      const payload = {
        full_name: form.value.full_name,
        login: form.value.login,
        role: form.value.role,
      }
      if (form.value.password) payload.password = form.value.password
      await api.put(`/users/${form.value.id}`, payload)
    } else {
      await api.post('/users', {
        full_name: form.value.full_name,
        login: form.value.login,
        password: form.value.password,
        role: form.value.role,
      })
    }
    dialog.value = false
    await load()
  } catch (e) {
    formError.value = e?.response?.data?.detail || 'Ошибка'
  } finally {
    saving.value = false
  }
}

// delete
const delDialog = ref(false)
const delTarget = ref(null)
const deleting = ref(false)

function askDelete(u) {
  delTarget.value = u
  delDialog.value = true
}

async function doDelete() {
  if (!delTarget.value) return
  deleting.value = true
  try {
    await api.delete(`/users/${delTarget.value.id}`)
    delDialog.value = false
    await load()
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Ошибка'
  } finally {
    deleting.value = false
  }
}

onMounted(async () => {
  if (!me.value) me.value = await refreshUser()
  await load()
})
</script>
