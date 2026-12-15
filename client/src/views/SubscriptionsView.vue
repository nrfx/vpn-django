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
  <div class="vv-page">
    <div class="d-flex flex-wrap justify-content-between align-items-end gap-3">
      <div>
        <h1 class="vv-title">Подписки</h1>
        <p class="vv-subtitle">
          {{ isSuperuser ? "Вы суперпользователь — видите подписки всех пользователей." : "Ваши подписки на VPN." }}
        </p>
      </div>
      <div class="d-flex flex-wrap align-items-center gap-2" v-if="isSuperuser && otpGood">
        <label class="small text-muted">Пользователь</label>
        <select class="form-select vv-select-user w-auto" v-model="filters.user" @change="applyFilters">
          <option value="">Все пользователи</option>
          <option v-for="client in clients" :value="client.user">{{ client.username }}</option>
        </select>
      </div>
    </div>

    <form @submit.prevent.stop="onSubscriptionAdd" class="vv-card vv-card-body mt-4">
      <div class="vv-card-title"><i class="bi bi-plus-lg"></i> Новая подписка</div>
      <div class="row g-2">
        <div class="col-md" v-if="isSuperuser && otpGood">
          <div class="form-floating">
            <select class="form-select" id="subUser" v-model="subscriptionToAdd.user">
              <option v-for="client in clients" :value="client.user">{{ client.username }}</option>
            </select>
            <label for="subUser">Клиент</label>
          </div>
        </div>
        <div class="col-md">
          <div class="form-floating">
            <select class="form-select" id="subTariff" v-model="subscriptionToAdd.tariff" required>
              <option v-for="tariff in tariffs" :value="tariff.id">{{ tariff.name }}</option>
            </select>
            <label for="subTariff">Тариф</label>
          </div>
        </div>
        <div class="col-md">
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
          <button class="btn btn-primary h-100 px-4">Добавить</button>
        </div>
      </div>
    </form>

    <div class="row g-3 mt-1">
      <div class="col-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Всего подписок</div>
          <div class="vv-stat-value">{{ stats.count }}</div>
        </div>
      </div>
      <div class="col-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Активных</div>
          <div class="vv-stat-value vv-good">{{ stats.active }}</div>
        </div>
      </div>
      <div class="col-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Неактивных</div>
          <div class="vv-stat-value">{{ stats.inactive }}</div>
        </div>
      </div>
    </div>

    <section class="vv-card overflow-hidden mt-4">
      <div class="table-responsive">
        <table class="vv-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Пользователь</th>
              <th>Тариф</th>
              <th>Статус</th>
              <th>Начало</th>
              <th>Окончание</th>
              <th class="text-end">Действия</th>
            </tr>
            <tr class="vv-filters">
              <td></td>
              <td></td>
              <td>
                <select class="form-select form-select-sm" v-model="filters.tariff" @change="applyFilters">
                  <option value="">Все тарифы</option>
                  <option v-for="tariff in tariffs" :value="tariff.id">{{ tariff.name }}</option>
                </select>
              </td>
              <td>
                <select class="form-select form-select-sm" v-model="filters.is_active" @change="applyFilters">
                  <option value="">Любые</option>
                  <option value="true">Активные</option>
                  <option value="false">Неактивные</option>
                </select>
              </td>
              <td></td>
              <td></td>
              <td></td>
            </tr>
          </thead>
          <tbody>
            <tr v-for="subscription in subscriptions">
              <td class="vv-mono text-muted">#{{ subscription.id }}</td>
              <td class="fw-medium">{{ subscription.user_name }}</td>
              <td>{{ subscription.tariff_name }}</td>
              <td>
                <span class="badge" :class="subscription.is_active ? 'bg-success' : 'bg-secondary'">
                  {{ subscription.is_active ? "Активна" : "Неактивна" }}
                </span>
              </td>
              <td class="vv-mono small text-nowrap">{{ formatDate(subscription.started_at) }}</td>
              <td class="vv-mono small text-nowrap">{{ formatDate(subscription.expires_at) }}</td>
              <td class="vv-actions">
                <button class="vv-icon-btn" @click="onSubscriptionEditClick(subscription)"
                  data-bs-toggle="modal" data-bs-target="#editSubscriptionModal">
                  <i class="bi bi-pencil"></i>
                </button>
                <button class="vv-icon-btn vv-danger" @click="onSubscriptionRemoveClick(subscription)">
                  <i class="bi bi-trash"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="subscriptions.length == 0" class="vv-empty">Подписок нет</div>

      <div class="vv-table-footer">
        <span>Всего: {{ count }}</span>
        <nav aria-label="Page navigation example">
          <ul class="pagination">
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
      </div>
    </section>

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
