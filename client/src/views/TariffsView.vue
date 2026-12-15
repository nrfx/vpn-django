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
  <div class="vv-page">
    <div>
      <h1 class="vv-title">Тарифы</h1>
      <p class="vv-subtitle">Нажмите на картинку, чтобы открыть её крупно.</p>
    </div>

    <form @submit.prevent.stop="onTariffAdd" v-if="isSuperuser && otpGood" class="vv-card vv-card-body mt-4">
      <div class="vv-card-title"><i class="bi bi-plus-lg"></i> Новый тариф</div>
      <div class="row g-2 align-items-center">
        <div class="col-md">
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
          <img :src="tariffAddPictureUrl" style="max-width: 100px;" class="rounded" alt="">
        </div>
        <div class="col-auto">
          <button class="btn btn-primary px-4" style="height: 58px;">Добавить</button>
        </div>
      </div>
    </form>

    <div class="row g-3 mt-1">
      <div class="col-6 col-lg-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Тарифов</div>
          <div class="vv-stat-value">{{ stats.count }}</div>
        </div>
      </div>
      <div class="col-6 col-lg-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Средняя цена</div>
          <div class="vv-stat-value">{{ stats.avg?.toFixed(2) }} ₽</div>
        </div>
      </div>
      <div class="col-12 col-lg-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Мин / Макс цена</div>
          <div class="vv-stat-value">{{ stats.min }} / {{ stats.max }} ₽</div>
        </div>
      </div>
    </div>

    <section class="vv-card overflow-hidden mt-4">
      <div class="table-responsive">
        <table class="vv-table">
          <thead>
            <tr>
              <th>Картинка</th>
              <th>Название</th>
              <th>Срок</th>
              <th>Цена</th>
              <th>Устройств</th>
              <th>Серверов</th>
              <th class="text-end">Действия</th>
            </tr>
            <tr class="vv-filters">
              <td></td>
              <td><input type="text" class="form-control form-control-sm" placeholder="Поиск…" v-model="search"></td>
              <td></td>
              <td><input type="number" class="form-control form-control-sm" placeholder="Цена до" v-model="priceTo"></td>
              <td><input type="number" class="form-control form-control-sm" placeholder="Устройств от" v-model="devicesFrom"></td>
              <td></td>
              <td></td>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in tariffsFiltered">
              <td>
                <img v-if="item.picture" :src="item.picture" class="vv-thumb" alt="" @click="pictureToShow = item.picture"
                  data-bs-toggle="modal" data-bs-target="#pictureModal">
              </td>
              <td class="fw-semibold">{{ item.name }}</td>
              <td class="vv-mono">{{ item.duration_days }} дн.</td>
              <td class="vv-mono">{{ item.price }} ₽</td>
              <td class="vv-mono">{{ item.device_limit }}</td>
              <td class="vv-mono">{{ item.servers.length }}</td>
              <td class="vv-actions">
                <button v-if="isSuperuser && otpGood" class="vv-icon-btn" @click="onTariffEditClick(item)" data-bs-toggle="modal"
                  data-bs-target="#editTariffModal">
                  <i class="bi bi-pencil"></i>
                </button>
                <button v-if="isSuperuser && otpGood" class="vv-icon-btn vv-danger" @click="onTariffRemoveClick(item)">
                  <i class="bi bi-trash"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="tariffsFiltered.length == 0" class="vv-empty">Тарифов не найдено</div>
      <div class="vv-table-footer">Показано {{ tariffsFiltered.length }} из {{ tariffs.length }}</div>
    </section>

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
