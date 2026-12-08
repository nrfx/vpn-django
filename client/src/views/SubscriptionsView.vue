<script setup>
import { onBeforeMount, ref, computed, watch } from 'vue'
import axios from "axios"
import Cookies from 'js-cookie'
import { storeToRefs } from "pinia";
import useProfileStore from "../stores/profileStore";

function emptySubscription() {
  return { tariff: "", expires_at: "", is_active: true }
}

const subscriptions = ref([])
const clients = ref([])
const tariffs = ref([])
const subscriptionToAdd = ref(emptySubscription())
const subscriptionToEdit = ref({})
const loading = ref(false)

const profileStore = useProfileStore();
const { isSuperuser, otpGood } = storeToRefs(profileStore);
const filters = ref({ user: "", tariff: "", is_active: "" });

function applyFilters() {
  page.value = 0;
  fetchSubscriptions();
  fetchStats();
}

const page = ref(0);
const pageItemsCount = 10;
const count = ref(0);

const pagesCount = computed(() => {
  return Math.ceil(count.value / pageItemsCount)
})

function formatDate(value) {
  return new Date(value).toLocaleString("ru-RU")
}

async function fetchSubscriptions() {
  loading.value = true
  const r = await axios.get("/api/subscriptions/",{
    params: { page: page.value + 1, user: filters.value.user, tariff: filters.value.tariff, is_active: filters.value.is_active }
  })
  subscriptions.value = r.data.results
  count.value = r.data.count
  loading.value = false
}

watch(page, () => {
  fetchSubscriptions()
})

const stats = ref({});

async function fetchStats() {
  const r = await axios.get("/api/subscriptions/stats/", {
    params: { user: filters.value.user, tariff: filters.value.tariff, is_active: filters.value.is_active }
  });
  stats.value = r.data;
}

async function fetchClients() {
  const r = await axios.get("/api/profile/")
  clients.value = r.data
}

async function fetchTariffs() {
  const r = await axios.get("/api/tariffs/")
  tariffs.value = r.data
}

async function onSubscriptionAdd() {
  await axios.post("/api/subscriptions/", { ...subscriptionToAdd.value })
  subscriptionToAdd.value = emptySubscription()
  await fetchSubscriptions()
  await fetchStats();
}

function onSubscriptionEditClick(subscription) {
  subscriptionToEdit.value = {
    ...subscription,
    expires_at: subscription.expires_at.slice(0, 16),
  }
}

async function onSubscriptionUpdate() {
  const { id, user, tariff, expires_at, is_active } = subscriptionToEdit.value
  await axios.put(`/api/subscriptions/${id}/`, { user, tariff, expires_at, is_active })
  await fetchSubscriptions()
  await fetchStats();
}

async function onSubscriptionRemoveClick(subscription) {
  if (!confirm(`Удалить подписку ${subscription.user_name} ?`)) return
  await axios.delete(`/api/subscriptions/${subscription.id}/`)
  await fetchSubscriptions()
  await fetchStats();
}

watch(isSuperuser, () => {
  if (isSuperuser.value) {
    fetchClients()
  }
})

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken")
  if (isSuperuser.value) {
    fetchClients()
  }
  await Promise.all([fetchSubscriptions(), fetchTariffs(), fetchStats()])
})
</script>

<template>
  <div class="container-fluid py-3">

    <form @submit.prevent.stop="onSubscriptionAdd">
      <div class="row g-2">
        <div class="col" v-if="isSuperuser && otpGood">
          <div class="form-floating">
            <select class="form-select" id="subUser" v-model="subscriptionToAdd.user">
              <option v-for="client in clients" :value="client.user">{{ client.username }}</option>
            </select>
            <label for="subUser">Клиент</label>
          </div>
        </div>
        <div class="col">
          <div class="form-floating">
            <select class="form-select" id="subTariff" v-model="subscriptionToAdd.tariff" required>
              <option v-for="tariff in tariffs" :value="tariff.id">{{ tariff.name }}</option>
            </select>
            <label for="subTariff">Тариф</label>
          </div>
        </div>
        <div class="col">
          <div class="form-floating">
            <input type="datetime-local" class="form-control" id="subExpires"
              v-model="subscriptionToAdd.expires_at" required />
            <label for="subExpires">Истекает</label>
          </div>
        </div>
        <div class="col-auto d-flex align-items-center">
          <div class="form-check">
            <input class="form-check-input" type="checkbox" id="subActive" v-model="subscriptionToAdd.is_active" />
            <label class="form-check-label" for="subActive">Активна</label>
          </div>
        </div>
        <div class="col-auto">
          <button class="btn btn-primary h-100">Добавить</button>
        </div>
      </div>
    </form>

    <div class="text-muted mt-3">
      Подписок: {{ stats.count }} ·
      активных: {{ stats.active }} ·
      неактивных: {{ stats.inactive }}
    </div>

    <div class="row g-2 mt-3">
      <div class="col" v-if="isSuperuser && otpGood">
        <select class="form-select" v-model="filters.user" @change="applyFilters">
          <option value="">Все пользователи</option>
          <option v-for="client in clients" :value="client.user">{{ client.username }}</option>
        </select>
      </div>
      <div class="col">
        <select class="form-select" v-model="filters.tariff" @change="applyFilters">
          <option value="">Все тарифы</option>
          <option v-for="tariff in tariffs" :value="tariff.id">{{ tariff.name }}</option>
        </select>
      </div>
      <div class="col">
        <select class="form-select" v-model="filters.is_active" @change="applyFilters">
          <option value="">Любые</option>
          <option value="true">Активные</option>
          <option value="false">Неактивные</option>
        </select>
      </div>
    </div>

    <div v-for="subscription in subscriptions"
      class="d-flex align-items-center border rounded p-3 mt-3">
      <div class="flex-grow-1 fs-5">
        {{ subscription.user_name }} - {{ subscription.tariff_name }}
      </div>
      <div class="me-4 text-muted">
        до {{ formatDate(subscription.expires_at) }}
        <span class="badge ms-2" :class="subscription.is_active ? 'bg-success' : 'bg-secondary'">
          {{ subscription.is_active ? "Активна" : "Неактивна" }}
        </span>
        <button class="btn btn-sm btn-outline-success ms-2" @click="onSubscriptionEditClick(subscription)"
          data-bs-toggle="modal" data-bs-target="#editSubscriptionModal">
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-sm btn-outline-danger ms-2" @click="onSubscriptionRemoveClick(subscription)">
          <i class="bi bi-trash"></i>
        </button>
      </div>
    </div>

    <nav class="mt-3" aria-label="Page navigation example">
      <ul class="pagination justify-content-center">
        <li class="page-item " @click="page -= 1" :class="{ disabled: page == 0 }" v-if="page > 0">
          <a class="page-link" href="#">Назад</a>
        </li>

        <li @click="page = page - 1" class="page-item" v-if="page - 1 >= 0"><a class="page-link">{{ page }}</a></li>
        <li class="page-item"><span class="page-link active">{{ page + 1 }}</span></li>
        <li @click="page = page + 1" class="page-item" v-if="page + 1 < pagesCount"><a class="page-link">{{ page + 2 }}</a></li>
        <li @click="page = page + 2" class="page-item" v-if="page + 2 < pagesCount"><a class="page-link">{{ page + 3 }}</a></li>
        <li @click="page = page + 3" class="page-item" v-if="page + 3 < pagesCount"><a class="page-link">{{ page + 4 }}</a></li>

        <li class="page-item" :class="{ disabled: page + 1 >= pagesCount }">
          <a class="page-link" href="#" @click="page += 1">Вперед</a>
        </li>
      </ul>
    </nav>
    <div class="modal fade" id="editSubscriptionModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактирование подписки</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="form-floating mb-2" v-if="isSuperuser && otpGood">
              <select class="form-select" id="editSubUser" v-model="subscriptionToEdit.user">
                <option v-for="client in clients" :value="client.user">{{ client.username }}</option>
              </select>
              <label for="editSubUser">Клиент</label>
            </div>
            <div class="form-floating mb-2">
              <select class="form-select" id="editSubTariff" v-model="subscriptionToEdit.tariff">
                <option v-for="tariff in tariffs" :value="tariff.id">{{ tariff.name }}</option>
              </select>
              <label for="editSubTariff">Тариф</label>
            </div>
            <div class="form-floating mb-2">
              <input type="datetime-local" class="form-control" id="editSubExpires"
                v-model="subscriptionToEdit.expires_at" required />
              <label for="editSubExpires">Истекает</label>
            </div>
            <div class="form-check">
              <input class="form-check-input" type="checkbox" id="editSubActive" v-model="subscriptionToEdit.is_active" />
              <label class="form-check-label" for="editSubActive">Активна</label>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal"
              @click="onSubscriptionUpdate">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>
