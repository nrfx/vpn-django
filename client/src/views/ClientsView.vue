<script setup>
import { onBeforeMount, ref, computed } from 'vue'
import axios from "axios"
import Cookies from 'js-cookie'
import { storeToRefs } from "pinia";
import useProfileStore from "../stores/profileStore";

const profileStore = useProfileStore();
const { isSuperuser, otpGood } = storeToRefs(profileStore);

const roles = [
  { value: 0, label: "Пользователь" },
  { value: 1, label: "Администратор" },
]

function emptyClient() {
  return { username: "", email: "", password: "", balance: 0, role: 0 }
}

const clients = ref([])
const clientToAdd = ref(emptyClient())
const clientToEdit = ref({})
const loading = ref(false)
const stats = ref({});
const search = ref("");
const filterRole = ref("");

const clientsFiltered = computed(() => {
  return clients.value.filter(c =>
    (c.username + " " + c.email).toLowerCase().includes(search.value.toLowerCase())
    && (filterRole.value === "" || c.role == filterRole.value)
  )
})

async function fetchStats() {
  const r = await axios.get("/api/profile/stats/");
  stats.value = r.data;
}

function roleLabel(value) {
  return roles.find(r => r.value === value)?.label
}

async function fetchClients() {
  loading.value = true
  const r = await axios.get("/api/profile/")
  clients.value = r.data
  loading.value = false
}

async function onClientAdd() {
  await axios.post("/api/profile/", { ...clientToAdd.value })
  clientToAdd.value = emptyClient()
  await fetchClients()
  await fetchStats();
}

function onClientEditClick(client) {
  clientToEdit.value = { ...client, password: "" }
}

async function onClientUpdate() {
  const { password, picture, ...rest } = clientToEdit.value
  const body = password ? { ...rest, password } : rest
  await axios.put(`/api/profile/${clientToEdit.value.id}/`, body)
  await fetchClients()
  await fetchStats();
}

async function onClientRemoveClick(client) {
  if (!confirm(`Удалить клиента ${client.username} вместе с подписками и платежами?`)) return
  await axios.delete(`/api/profile/${client.id}/`)
  await fetchClients()
  await fetchStats();
}

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken")
  await fetchClients()
  await fetchStats();
})
</script>

<template>
  <div class="vv-page">
    <div>
      <h1 class="vv-title">Клиенты</h1>
      <p class="vv-subtitle">Пользователи сервиса, их баланс и роли.</p>
    </div>

    <form @submit.prevent.stop="onClientAdd" v-if="isSuperuser && otpGood" class="vv-card vv-card-body mt-4">
      <div class="vv-card-title"><i class="bi bi-plus-lg"></i> Новый клиент</div>
      <div class="row g-2">
        <div class="col-md">
          <div class="form-floating">
            <input type="text" class="form-control" id="clientUsername" v-model="clientToAdd.username" required />
            <label for="clientUsername">Логин</label>
          </div>
        </div>
        <div class="col-md">
          <div class="form-floating">
            <input type="email" class="form-control" id="clientEmail" v-model="clientToAdd.email" />
            <label for="clientEmail">Email</label>
          </div>
        </div>
        <div class="col-md">
          <div class="form-floating">
            <input type="password" class="form-control" id="clientPassword" v-model="clientToAdd.password" required />
            <label for="clientPassword">Пароль</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <input type="number" min="0" step="0.01" class="form-control" id="clientBalance"
              v-model="clientToAdd.balance" required />
            <label for="clientBalance">Баланс</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <select class="form-select" id="clientRole" v-model="clientToAdd.role">
              <option v-for="role in roles" :value="role.value">{{ role.label }}</option>
            </select>
            <label for="clientRole">Роль</label>
          </div>
        </div>
        <div class="col-auto">
          <button class="btn btn-primary h-100 px-4">Добавить</button>
        </div>
      </div>
    </form>

    <div class="row g-3 mt-1">
      <div class="col-6 col-lg-3">
        <div class="vv-stat">
          <div class="vv-stat-label">Клиентов</div>
          <div class="vv-stat-value">{{ stats.count }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="vv-stat">
          <div class="vv-stat-label">Общий баланс</div>
          <div class="vv-stat-value">{{ stats.total_balance }} ₽</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="vv-stat">
          <div class="vv-stat-label">Средний баланс</div>
          <div class="vv-stat-value">{{ stats.avg_balance?.toFixed(2) }} ₽</div>
        </div>
      </div>
      <div class="col-6 col-lg-3">
        <div class="vv-stat">
          <div class="vv-stat-label">Админов</div>
          <div class="vv-stat-value">{{ stats.admins }}</div>
        </div>
      </div>
    </div>

    <section class="vv-card overflow-hidden mt-4">
      <div class="table-responsive">
        <table class="vv-table">
          <thead>
            <tr>
              <th>Логин</th>
              <th>Email</th>
              <th>Баланс</th>
              <th>Роль</th>
              <th class="text-end">Действия</th>
            </tr>
            <tr class="vv-filters">
              <td colspan="2">
                <input type="text" class="form-control form-control-sm" placeholder="Поиск по логину или email" v-model="search">
              </td>
              <td></td>
              <td>
                <select class="form-select form-select-sm" v-model="filterRole">
                  <option value="">Все роли</option>
                  <option v-for="role in roles" :value="role.value">{{ role.label }}</option>
                </select>
              </td>
              <td></td>
            </tr>
          </thead>
          <tbody>
            <tr v-for="client in clientsFiltered">
              <td class="fw-semibold">{{ client.username }}</td>
              <td class="text-muted">{{ client.email || "email не указан" }}</td>
              <td class="vv-mono">{{ client.balance }} ₽</td>
              <td>
                <span class="badge" :class="client.role == 1 ? 'bg-warning' : 'bg-secondary'">{{ roleLabel(client.role) }}</span>
              </td>
              <td class="vv-actions">
                <button v-if="isSuperuser && otpGood" class="vv-icon-btn" @click="onClientEditClick(client)"
                  data-bs-toggle="modal" data-bs-target="#editClientModal">
                  <i class="bi bi-pencil"></i>
                </button>
                <button v-if="isSuperuser && otpGood" class="vv-icon-btn vv-danger" @click="onClientRemoveClick(client)">
                  <i class="bi bi-trash"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="clientsFiltered.length == 0" class="vv-empty">Клиентов не найдено</div>
      <div class="vv-table-footer">Показано {{ clientsFiltered.length }} из {{ clients.length }}</div>
    </section>

    <div class="modal fade" id="editClientModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактирование клиента</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="form-floating mb-2">
              <input type="text" class="form-control" id="editClientUsername" v-model="clientToEdit.username" required />
              <label for="editClientUsername">Логин</label>
            </div>
            <div class="form-floating mb-2">
              <input type="email" class="form-control" id="editClientEmail" v-model="clientToEdit.email" />
              <label for="editClientEmail">Email</label>
            </div>
            <div class="form-floating mb-2">
              <input type="password" class="form-control" id="editClientPassword" v-model="clientToEdit.password"
                placeholder="Новый пароль" />
              <label for="editClientPassword">Новый пароль (пусто — не менять)</label>
            </div>
            <div class="row g-2">
              <div class="col">
                <div class="form-floating">
                  <input type="number" min="0" step="0.01" class="form-control" id="editClientBalance"
                    v-model="clientToEdit.balance" required />
                  <label for="editClientBalance">Баланс</label>
                </div>
              </div>
              <div class="col">
                <div class="form-floating">
                  <select class="form-select" id="editClientRole" v-model="clientToEdit.role">
                    <option v-for="role in roles" :value="role.value">{{ role.label }}</option>
                  </select>
                  <label for="editClientRole">Роль</label>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal"
              @click="onClientUpdate">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>
