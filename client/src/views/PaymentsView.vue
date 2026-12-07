<script setup>
import { onBeforeMount, ref } from 'vue'
import axios from "axios"
import Cookies from 'js-cookie'
import { storeToRefs } from "pinia";
import useProfileStore from "../stores/profileStore";

const statuses = [
  { value: "pending", label: "В обработке", badge: "bg-warning text-dark" },
  { value: "success", label: "Успешно", badge: "bg-success" },
  { value: "failed", label: "Ошибка", badge: "bg-danger" },
]

function emptyPayment() {
  return { subscription: null, amount: "", status: "pending" }
}

const payments = ref([])
const clients = ref([]) 
const subscriptions = ref([])
const paymentToAdd = ref(emptyPayment())
const paymentToEdit = ref({})
const loading = ref(false)

const profileStore = useProfileStore();
const { isSuperuser } = storeToRefs(profileStore);
const filterUser = ref("");

function statusOf(value) {
  return statuses.find(s => s.value === value)
}

function formatDate(value) {
  return new Date(value).toLocaleString("ru-RU")
}

async function fetchPayments() {
  loading.value = true
  const r = await axios.get("/api/payments/",{
    params: { user: filterUser.value }
  })
  payments.value = r.data
  loading.value = false
}

async function fetchClients() {
  const r = await axios.get("/api/profile/")
  clients.value = r.data
}

async function fetchSubscriptions() {
  const r = await axios.get("/api/subscriptions/")
  subscriptions.value = r.data
}

async function onPaymentAdd() {
  await axios.post("/api/payments/", { ...paymentToAdd.value })
  paymentToAdd.value = emptyPayment()
  await fetchPayments()
}

function onPaymentEditClick(payment) {
  paymentToEdit.value = { ...payment }
}

async function onPaymentUpdate() {
  const { id, subscription, amount, status } = paymentToEdit.value
  await axios.put(`/api/payments/${id}/`, { subscription, amount, status })
  await fetchPayments()
}

async function onPaymentRemoveClick(payment) {
  if (!confirm(`Удалить платёж ${payment.user_name} на ${payment.amount} ₽?`)) return
  await axios.delete(`/api/payments/${payment.id}/`)
  await fetchPayments()
}

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken")
  await Promise.all([fetchPayments(), fetchClients(), fetchSubscriptions()])
})
</script>

<template>
  <div class="container-fluid py-3">

    <form @submit.prevent.stop="onPaymentAdd">
      <div class="row g-2">
        <div class="col">
          <div class="form-floating">
            <select class="form-select" id="paySubscription" v-model="paymentToAdd.subscription">
              <option :value="null">Без подписки</option>
              <option v-for="subscription in subscriptions" :value="subscription.id">
                {{ subscription.user_name }} — {{ subscription.tariff_name }}
              </option>
            </select>
            <label for="paySubscription">Подписка</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <input type="number" min="0" step="0.01" class="form-control" id="payAmount"
              v-model="paymentToAdd.amount" required />
            <label for="payAmount">Сумма</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <select class="form-select" id="payStatus" v-model="paymentToAdd.status">
              <option v-for="status in statuses" :value="status.value">{{ status.label }}</option>
            </select>
            <label for="payStatus">Статус</label>
          </div>
        </div>
        <div class="col-auto">
          <button class="btn btn-primary h-100">Добавить</button>
        </div>
      </div>
    </form>

    <div v-if="isSuperuser" class="mt-3">
      <select class="form-select" v-model="filterUser" @change="fetchPayments">
        <option value="">Все пользователи</option>
        <option v-for="client in clients" :value="client.user">{{ client.username }}</option>
      </select>
    </div>

    <div v-for="payment in payments"
      class="d-flex align-items-center border rounded p-3 mt-3">
      <div class="flex-grow-1">
        <div class="fs-5">{{ payment.user_name }} — {{ payment.amount }} ₽</div>
        <div class="text-muted small">
          {{ payment.subscription_name ? `Подписка: ${payment.subscription_name}` : "Без подписки" }}
        </div>
      </div>
      <div class="me-4 text-muted">
        {{ formatDate(payment.created_at) }}
        <span class="badge ms-2" :class="statusOf(payment.status)?.badge">
          {{ statusOf(payment.status)?.label }}
        </span>
        <button class="btn btn-sm btn-outline-success ms-2" @click="onPaymentEditClick(payment)"
          data-bs-toggle="modal" data-bs-target="#editPaymentModal">
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-sm btn-outline-danger ms-2" @click="onPaymentRemoveClick(payment)">
          <i class="bi bi-trash"></i>
        </button>
      </div>
    </div>

    <div class="modal fade" id="editPaymentModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактирование платежа</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="form-floating mb-2">
              <select class="form-select" id="editPayUser" v-model="paymentToEdit.user">
                <option v-for="client in clients" :value="client.user">{{ client.username }}</option>
              </select>
              <label for="editPayUser">Клиент</label>
            </div>
            <div class="form-floating mb-2">
              <select class="form-select" id="editPaySubscription" v-model="paymentToEdit.subscription">
                <option :value="null">Без подписки</option>
                <option v-for="subscription in subscriptions" :value="subscription.id">
                  {{ subscription.user_name }} — {{ subscription.tariff_name }}
                </option>
              </select>
              <label for="editPaySubscription">Подписка</label>
            </div>
            <div class="row g-2">
              <div class="col">
                <div class="form-floating">
                  <input type="number" min="0" step="0.01" class="form-control" id="editPayAmount"
                    v-model="paymentToEdit.amount" required />
                  <label for="editPayAmount">Сумма</label>
                </div>
              </div>
              <div class="col">
                <div class="form-floating">
                  <select class="form-select" id="editPayStatus" v-model="paymentToEdit.status">
                    <option v-for="status in statuses" :value="status.value">{{ status.label }}</option>
                  </select>
                  <label for="editPayStatus">Статус</label>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal"
              @click="onPaymentUpdate">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>
