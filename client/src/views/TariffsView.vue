<script setup>
import { computed, onBeforeMount, ref } from 'vue'
import axios from "axios"
import Cookies from 'js-cookie';
import { storeToRefs } from "pinia";
import useProfileStore from "../stores/profileStore";

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
})

const tariffToAdd = ref({
  name: "",
  duration_days: 30,
  price: "",
  device_limit: 1,
  servers: [],
});
const tariffs = ref([]);
const tariffToEdit = ref({});
const tariffsPictureRef = ref();
const tariffAddPictureUrl = ref();
const tariffsEditPictureRef = ref();
const tariffEditPictureUrl = ref();
const pictureToShow = ref();
const servers = ref([]);
const stats = ref({});
const search = ref("");
const priceTo = ref("");
const devicesFrom = ref("");

const tariffsFiltered = computed(() => {
  return tariffs.value.filter(t =>
    (t.name + " " + t.duration_days).toLowerCase().includes(search.value.toLowerCase())
    && (priceTo.value === "" || Number(t.price) <= priceTo.value)
    && (devicesFrom.value === "" || t.device_limit >= devicesFrom.value)
  )
})

const loading = ref(false);

const profileStore = useProfileStore();
const { isSuperuser, otpGood } = storeToRefs(profileStore);

async function fetchStats() {
  const r = await axios.get("/api/tariffs/stats/");
  stats.value = r.data;
}

async function fetchTariffs() {
  loading.value = true;
  const r = await axios.get("/api/tariffs/");
  console.log(r.data)
  tariffs.value = r.data;
  loading.value = false;
}

async function fetchServers() {
  const r = await axios.get("/api/servers/");
  servers.value = r.data;
}

async function onLoadClick() {
  await fetchTariffs()
}

async function onTariffAdd() {
  const formData = new FormData();

  formData.append('picture', tariffsPictureRef.value.files[0]);

  formData.set('name', tariffToAdd.value.name);
  formData.set('duration_days', tariffToAdd.value.duration_days);
  formData.set('price', tariffToAdd.value.price);
  formData.set('device_limit', tariffToAdd.value.device_limit);

  for (let id of tariffToAdd.value.servers) {
    formData.append('servers', id);
  }
  await axios.post("/api/tariffs/", formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  await fetchTariffs();
  await fetchStats();
  tariffToAdd.value = { name: "", duration_days: 30, price: "", device_limit: 1, servers: [] };
}

function onTariffEditClick(tariff) {
  tariffToEdit.value = {...tariff};
  tariffEditPictureUrl.value = tariff.picture;
  tariffsEditPictureRef.value.value = "";
}

async function onUpdateTariff() {
  const formData = new FormData();
  formData.set('name', tariffToEdit.value.name);
  formData.set('duration_days', tariffToEdit.value.duration_days);
  formData.set('price', tariffToEdit.value.price);
  formData.set('device_limit', tariffToEdit.value.device_limit);
  for (let id of tariffToEdit.value.servers) {
    formData.append('servers', id);
  }
  if (tariffsEditPictureRef.value.files[0]) {
    formData.append('picture', tariffsEditPictureRef.value.files[0]);
  }
  await axios.put(`/api/tariffs/${tariffToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  await fetchTariffs();
  await fetchStats();
}
async function onTariffRemoveClick(tariff) {
  if (!confirm(`Удалить тариф ${tariff.name}?`)) return
  console.log("remove", tariff)
  await axios.delete(`/api/tariffs/${tariff.id}/`);
  await fetchTariffs(); 
  await fetchStats();
}

async function onTariffPictureChange() {
  tariffAddPictureUrl.value = URL.createObjectURL(tariffsPictureRef.value.files[0]);
}

function onTariffEditPictureChange() {
  tariffEditPictureUrl.value = URL.createObjectURL(tariffsEditPictureRef.value.files[0]);
}

onBeforeMount(async() => {
  await fetchTariffs();
  await fetchServers();
  await fetchStats();
})





</script>

<template>
  <div class="container-fluid py-3">

    <form @submit.prevent.stop="onTariffAdd" v-if="isSuperuser && otpGood">
      <div class="row">
        <div class="col">
          <div class="form-floating">
            <input type="text" class="form-control" id="tariffName" v-model="tariffToAdd.name" required />
            <label for="tariffName">Название</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <input type="number" min="1" class="form-control" id="tariffDays" v-model="tariffToAdd.duration_days"
              required />
            <label for="tariffDays">Срок (дни)</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <input type="number" min="0" step="0.01" class="form-control" id="tariffPrice" v-model="tariffToAdd.price"
              required />
            <label for="tariffPrice">Цена</label>
          </div>
        </div>
        <div class="col-auto">
          <div class="form-floating">
            <input type="number" min="1" class="form-control" id="tariffLimit" v-model="tariffToAdd.device_limit"
              required />
            <label for="tariffLimit">Лимит устройств</label>
          </div>
        </div>
        <div class="col-auto">
          <select class="form-select" multiple v-model="tariffToAdd.servers" style="height: 58px;">
            <option v-for="server in servers" :value="server.id">{{ server.name }} ({{ server.country }})</option>
          </select>
        </div>
        <div class="col-auto">
          <input class="form-control" type="file" ref="tariffsPictureRef" @change="onTariffPictureChange">
        </div>
        <div class="col-auto">
          <img :src="tariffAddPictureUrl" style="max-width: 100px;" alt="">
        </div>
        <div class="col-auto">
          <button class="btn btn-primary">Добавить</button>
        </div>
      </div>
    </form>

    <div class="text-muted mt-3">
      Тарифов: {{ stats.count }} ·
      средняя цена: {{ stats.avg?.toFixed(2) }} ₽ ·
      от {{ stats.min }} до {{ stats.max }} ₽
    </div>
    
    <div class="row g-2 mt-1">
      <div class="col">
        <input type="text" class="form-control" placeholder="Поиск по названию" v-model="search">
      </div>
      <div class="col-auto">
        <input type="number" class="form-control" placeholder="Цена до" v-model="priceTo">
      </div>
      <div class="col-auto">
        <input type="number" class="form-control" placeholder="Устройств от" v-model="devicesFrom">
      </div>
    </div>

    <div v-for="item in tariffsFiltered" class="d-flex align-items-center border rounded p-3 mt-3">
      <div class="flex-grow-1 fs-5">{{ item.name }}</div>
      <div v-show="item.picture" class="me-2">
        <img :src="item.picture" style="max-width: 100px; cursor: pointer;" alt="" @click="pictureToShow = item.picture"
          data-bs-toggle="modal" data-bs-target="#pictureModal">
      </div>
      <div class="me-4 text-muted">
        {{ item.duration_days }} дн. · {{ item.price }} ₽ · {{ item.device_limit }} устр. · {{ item.servers.length }} серв.
        <button v-if="isSuperuser && otpGood" class="btn btn-sm btn-outline-success ms-2" @click="onTariffEditClick(item)" data-bs-toggle="modal"
          data-bs-target="#editTariffModal">
          <i class="bi bi-pen-fill"></i>
        </button>
        <button v-if="isSuperuser && otpGood" class="btn btn-sm btn-outline-danger ms-2" @click="onTariffRemoveClick(item)">
          <i class="bi bi-trash"></i>
        </button>
      </div>
    </div>

    <div class="modal fade" id="editTariffModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5" id="editTariffModalLabel">Редактирование тарифа</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row">
              <div class="col">
                <div class="form-floating mb-2">
                  <input type="text" class="form-control" id="editName" v-model="tariffToEdit.name" required />
                  <label for="editName">Название</label>
                </div>
              </div>
              <div class="col-auto">
                <div class="form-floating mb-2">
                  <input type="number" min="1" class="form-control" id="editDays" v-model="tariffToEdit.duration_days"
                    required />
                  <label for="editDays">Срок (дни)</label>
                </div>
              </div>
              <div class="col-auto">
                <div class="form-floating mb-2">
                  <input type="number" min="0" step="0.01" class="form-control" id="editPrice"
                    v-model="tariffToEdit.price" required />
                  <label for="editPrice">Цена</label>
                </div>
              </div>
              <div class="col-auto">
                <div class="form-floating mb-2">
                  <input type="number" min="1" class="form-control" id="editLimit" v-model="tariffToEdit.device_limit"
                    required />
                  <label for="editLimit">Лимит устройств</label>
                </div>
              </div>
              <div class="col-auto">
                <input class="form-control" type="file" ref="tariffsEditPictureRef" @change="onTariffEditPictureChange">
              </div>
              <div class="col-auto">
                <img :src="tariffEditPictureUrl" style="max-width: 100px;" alt="">
              </div>
            </div>
            <label class="form-label mt-2">Серверы</label>
            <select class="form-select" multiple v-model="tariffToEdit.servers" size="8">
              <option v-for="server in servers" :value="server.id">{{ server.name }} ({{ server.country }})</option>
            </select>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button type="button" class="btn btn-primary" data-bs-dismiss="modal"
              @click="onUpdateTariff">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
    <div class="modal fade" id="pictureModal" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-body text-center">
            <img :src="pictureToShow" class="img-fluid" alt="">
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>
