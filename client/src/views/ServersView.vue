<script setup>
import { ref, onBeforeMount, watch, computed } from 'vue'
import axios from "axios"
import { storeToRefs } from "pinia";
import useProfileStore from "../stores/profileStore";

const profileStore = useProfileStore();
const { isSuperuser, otpGood } = storeToRefs(profileStore);

const servers = ref([]);
const serverToAdd = ref({ protocol: "vless", is_active: true });
const serverToEdit = ref({});
const serversPictureRef = ref();
const serverAddPictureUrl = ref();
const serversEditPictureRef = ref();
const serverEditPictureUrl = ref();
const pictureToShow = ref();
const albumServer = ref({});
const albumPhotos = ref([]);
const albumPictureRef = ref();
const stats = ref({});
const search = ref("");
const filterProtocol = ref("");
const filterCountry = ref("");
const filterActive = ref("");

const serversFiltered = computed(() => {
  return servers.value.filter(s =>
    (s.name + " " + s.city + " " + s.ip_address).toLowerCase().includes(search.value.toLowerCase())
    && (filterProtocol.value == "" || s.protocol == filterProtocol.value)
    && (filterCountry.value == "" || s.country == filterCountry.value)
    && (filterActive.value == "" || s.is_active == filterActive.value)
  )
})

async function fetchStats() {
  const r = await axios.get("/api/servers/stats/");
  stats.value = r.data;
}

async function fetchServers() {
  const r = await axios.get("/api/servers/");
  servers.value = r.data;
}

async function onServerAdd() {
  const formData = new FormData();

  formData.append('picture', serversPictureRef.value.files[0]);

  formData.set('name', serverToAdd.value.name);
  formData.set('country', serverToAdd.value.country);
  formData.set('city', serverToAdd.value.city);
  formData.set('ip_address', serverToAdd.value.ip_address);
  formData.set('protocol', serverToAdd.value.protocol);
  formData.set('is_active', serverToAdd.value.is_active);

  await axios.post("/api/servers/", formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  await fetchServers();
  await fetchStats();
  serverToAdd.value = { protocol: "vless", is_active: true };
}

async function onServerPictureChange() {
  serverAddPictureUrl.value = URL.createObjectURL(serversPictureRef.value.files[0]);
}

function onServerEditClick(server) {
  serverToEdit.value = {...server};
  serverEditPictureUrl.value = server.picture;
  serversEditPictureRef.value.value = "";
}

function onServerEditPictureChange() {
  serverEditPictureUrl.value = URL.createObjectURL(serversEditPictureRef.value.files[0]);
}

async function onUpdateServer() {
  const formData = new FormData();
  formData.set('name', serverToEdit.value.name);
  formData.set('country', serverToEdit.value.country);
  formData.set('city', serverToEdit.value.city);
  formData.set('ip_address', serverToEdit.value.ip_address);
  formData.set('protocol', serverToEdit.value.protocol);
  formData.set('is_active', serverToEdit.value.is_active);
  if (serversEditPictureRef.value.files[0]) {
    formData.append('picture', serversEditPictureRef.value.files[0]);
  }
  await axios.put(`/api/servers/${serverToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  await fetchServers();
  await fetchStats();
}

async function onServerRemoveClick(server) {
  if (!confirm(`Удалить сервер ${server.name}?`)) return
  await axios.delete(`/api/servers/${server.id}/`);
  await fetchServers();
  await fetchStats();
}

async function fetchAlbum() {
  const r = await axios.get(`/api/servers/${albumServer.value.id}/photos/`);
  albumPhotos.value = r.data;
}

async function onAlbumClick(server) {
  albumServer.value = server;
  if (albumPictureRef.value) {
    albumPictureRef.value.value = "";
  }
  await fetchAlbum();
}

async function onAlbumPhotoAdd() {
  const formData = new FormData();
  formData.append('picture', albumPictureRef.value.files[0]);
  formData.set('server', albumServer.value.id);

  await axios.post("/api/server-photos/", formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  albumPictureRef.value.value = "";
  await fetchAlbum();
}

async function onAlbumPhotoRemove(photo) {
  await axios.delete(`/api/server-photos/${photo.id}/`);
  await fetchAlbum();
}

onBeforeMount(async () => {
  await fetchServers();
  await fetchStats();
})


</script>

<template>
  <div class="container-fluid py-3">
    <h1>Серверы</h1>
    <form @submit.prevent.stop="onServerAdd" v-if="isSuperuser && otpGood">
    <div class="row g-2 align-items-center">
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" id="serverName" v-model="serverToAdd.name" required>
          <label for="serverName">Название</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" id="serverCountry" v-model="serverToAdd.country" required>
          <label for="serverCountry">Страна</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" id="serverCity" v-model="serverToAdd.city" required>
          <label for="serverCity">Город</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input type="text" class="form-control" id="serverIp" v-model="serverToAdd.ip_address" required>
          <label for="serverIp">IP-адрес</label>
        </div>
      </div>

      <div class="col-auto">
        <div class="form-floating">
          <select class="form-select" id="serverProtocol" v-model="serverToAdd.protocol">
            <option value="vless">VLESS</option>
            <option value="trojan">Trojan</option>
            <option value="hysteria2">Hysteria2</option>
          </select>
          <label for="serverProtocol">Протокол</label>
        </div>
      </div>
      <div class="col-auto">
        <div class="form-check">
          <input class="form-check-input" type="checkbox" id="serverActive" v-model="serverToAdd.is_active">
          <label class="form-check-label" for="serverActive">Работает</label>
        </div>
      </div>
      <div class="col-auto">
        <input class="form-control" type="file" accept="image/*" ref="serversPictureRef" @change="onServerPictureChange">
      </div>
      <div class="col-auto">
        <img :src="serverAddPictureUrl" style="max-height: 50px;" alt="">
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>

    <div class="text-muted mt-3">
      Серверов: {{ stats.count }} ·
      работает: {{ stats.active }} ·
      стран: {{ stats.countries }}
    </div>

    <div class="row g-2 mt-1">
      <div class="col">
        <input type="text" class="form-control" placeholder="Поиск по названию, городу, IP" v-model="search">
      </div>
      <div class="col-auto">
        <select class="form-select" v-model="filterProtocol">
          <option value="">Любой протокол</option>
          <option value="vless">VLESS</option>
          <option value="trojan">Trojan</option>
          <option value="hysteria2">Hysteria2</option>
        </select>
      </div>
      <div class="col-auto">
        <select class="form-select" v-model="filterCountry">
          <option value="">Любая страна</option>
          <option v-for="server in servers" :value="server.country">{{ server.country }}</option>
        </select>
      </div>
      <div class="col-auto">
        <select class="form-select" v-model="filterActive">
          <option value="">Любые</option>
          <option :value="true">Работает</option>
          <option :value="false">Отключён</option>
        </select>
      </div>
    </div>

    <div v-for="server in serversFiltered" class="d-flex align-items-center border rounded p-3 mt-3">
    <div v-show="server.picture" class="me-3">
      <img :src="server.picture" style="max-height: 40px; cursor: pointer;" alt=""
           @click="pictureToShow = server.picture"
           data-bs-toggle="modal" data-bs-target="#serverPictureModal">
    </div>
    <div class="flex-grow-1">
      <div class="fs-5">{{ server.name }}</div>
      <div class="text-muted small">{{ server.country }}, {{ server.city }} · {{ server.ip_address }}</div>
    </div>
    <div class="me-4 text-muted">
      {{ server.protocol }}
      <span class="badge ms-2" :class="server.is_active ? 'bg-success' : 'bg-secondary'">
        {{ server.is_active ? "Работает" : "Отключён" }}
      </span>
      <button class="btn btn-sm btn-outline-primary ms-2" @click="onAlbumClick(server)" data-bs-toggle="modal"
              data-bs-target="#albumModal">
              <i class="bi bi-images"></i>
      </button>
      <button v-if="isSuperuser && otpGood" class="btn btn-sm btn-outline-success ms-2" @click="onServerEditClick(server) "
              data-bs-toggle="modal" data-bs-target="#editServerModal">
        <i class="bi bi-pen-fill"></i>
      </button>
      <button v-if="isSuperuser && otpGood" class="btn btn-sm btn-outline-danger ms-2" @click="onServerRemoveClick(server)">
        <i class="bi bi-trash"></i>
      </button>
    </div>
  </div>

    <div class="modal fade" id="editServerModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактирование сервера</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <input type="text" class="form-control" id="editServerName" v-model="serverToEdit.name">
            <label for="editServerName">Название</label>
          </div>
          <div class="row g-2 mb-2">
            <div class="col">
              <div class="form-floating">
                <input type="text" class="form-control" id="editServerCountry" v-model="serverToEdit.country">
                <label for="editServerCountry">Страна</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <input type="text" class="form-control" id="editServerCity" v-model="serverToEdit.city">
                <label for="editServerCity">Город</label>
              </div>
            </div>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" id="editServerIp" v-model="serverToEdit.ip_address">
            <label for="editServerIp">IP-адрес</label>
          </div>
          <div class="form-floating mb-2">
            <select class="form-select" id="editServerProtocol" v-model="serverToEdit.protocol">
              <option value="vless">VLESS</option>
              <option value="trojan">Trojan</option>
              <option value="hysteria2">Hysteria2</option>
            </select>
            <label for="editServerProtocol">Протокол</label>
          </div>
          <div class="form-check mb-2">
            <input class="form-check-input" type="checkbox" id="editServerActive" v-model="serverToEdit.is_active">
            <label class="form-check-label" for="editServerActive">Работает</label>
          </div>
          <input class="form-control mb-2" type="file" accept="image/*" ref="serversEditPictureRef" @change="onServerEditPictureChange">
          <img :src="serverEditPictureUrl" style="max-height: 80px;" alt="">
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="onUpdateServer">Сохранить</button>
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="serverPictureModal" tabindex="-1">
    <div class="modal-dialog modal-lg modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-body text-center">
          <img :src="pictureToShow" class="img-fluid" alt="">
        </div>
      </div>
    </div>
  </div>
   <div class="modal fade" id="albumModal" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Альбом: {{ albumServer.name }}</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent.stop="onAlbumPhotoAdd" v-if="isSuperuser && otpGood">
              <div class="row g-2">
                <div class="col">
                  <input class="form-control" type="file" accept="image/*" ref="albumPictureRef" required>
                </div>
                <div class="col-auto">
                  <button class="btn btn-primary">Загрузить</button>
                </div>
              </div>
            </form>

            <div class="row g-2 mt-1">
              <div class="col-3" v-for="photo in albumPhotos">
                <img :src="photo.picture" class="img-fluid rounded" alt="">
                <button v-if="isSuperuser && otpGood" class="btn btn-sm btn-outline-danger mt-1" @click="onAlbumPhotoRemove(photo)">
                  <i class="bi bi-trash"></i>
                </button>
              </div>
            </div>
            <div v-if="albumPhotos.length == 0" class="text-muted mt-2">Фото пока нет</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
    
</style>