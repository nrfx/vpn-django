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
  <div class="vv-page">
    <div>
      <h1 class="vv-title">Серверы</h1>
      <p class="vv-subtitle">Нажмите на картинку, чтобы открыть её крупно, или на «Альбом», чтобы посмотреть фото дата-центра.</p>
    </div>

    <form @submit.prevent.stop="onServerAdd" v-if="isSuperuser && otpGood" class="vv-card vv-card-body mt-4">
      <div class="vv-card-title"><i class="bi bi-plus-lg"></i> Добавить сервер</div>
      <div class="row g-2 align-items-center">
        <div class="col-md">
          <div class="form-floating">
            <input type="text" class="form-control" id="serverName" v-model="serverToAdd.name" required>
            <label for="serverName">Название</label>
          </div>
        </div>
        <div class="col-md">
          <div class="form-floating">
            <input type="text" class="form-control" id="serverCountry" v-model="serverToAdd.country" required>
            <label for="serverCountry">Страна</label>
          </div>
        </div>
        <div class="col-md">
          <div class="form-floating">
            <input type="text" class="form-control" id="serverCity" v-model="serverToAdd.city" required>
            <label for="serverCity">Город</label>
          </div>
        </div>
        <div class="col-md">
          <div class="form-floating">
            <input type="text" class="form-control vv-mono" id="serverIp" v-model="serverToAdd.ip_address" required>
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
          <img :src="serverAddPictureUrl" style="max-height: 50px;" class="rounded" alt="">
        </div>
        <div class="col-auto">
          <button class="btn btn-primary px-4" style="height: 58px;">Добавить</button>
        </div>
      </div>
    </form>

    <div class="row g-3 mt-1">
      <div class="col-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Серверов</div>
          <div class="vv-stat-value">{{ stats.count }}</div>
        </div>
      </div>
      <div class="col-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Работает</div>
          <div class="vv-stat-value vv-good">{{ stats.active }}</div>
        </div>
      </div>
      <div class="col-4">
        <div class="vv-stat">
          <div class="vv-stat-label">Стран</div>
          <div class="vv-stat-value">{{ stats.countries }}</div>
        </div>
      </div>
    </div>

    <div class="vv-card vv-card-body mt-4">
      <div class="row g-2">
        <div class="col-md">
          <input type="text" class="form-control" placeholder="Поиск по названию, городу, IP" v-model="search">
        </div>
        <div class="col-md-auto">
          <select class="form-select" v-model="filterProtocol">
            <option value="">Любой протокол</option>
            <option value="vless">VLESS</option>
            <option value="trojan">Trojan</option>
            <option value="hysteria2">Hysteria2</option>
          </select>
        </div>
        <div class="col-md-auto">
          <select class="form-select" v-model="filterCountry">
            <option value="">Любая страна</option>
            <option v-for="server in servers" :value="server.country">{{ server.country }}</option>
          </select>
        </div>
        <div class="col-md-auto">
          <select class="form-select" v-model="filterActive">
            <option value="">Любые</option>
            <option :value="true">Работает</option>
            <option :value="false">Отключён</option>
          </select>
        </div>
      </div>
    </div>

    <div class="row g-3 mt-1">
      <div class="col-sm-6 col-lg-4 col-xl-3" v-for="server in serversFiltered">
        <article class="vv-card vv-server">
          <div class="vv-server-cover">
            <img v-show="server.picture" :src="server.picture" alt=""
              @click="pictureToShow = server.picture"
              data-bs-toggle="modal" data-bs-target="#serverPictureModal">
            <button class="vv-cover-tag" @click="onAlbumClick(server)" data-bs-toggle="modal"
              data-bs-target="#albumModal">
              <i class="bi bi-images"></i> Альбом
            </button>
          </div>
          <div class="p-3 d-flex flex-column gap-2 flex-grow-1">
            <div class="d-flex justify-content-between align-items-start gap-2">
              <div>
                <div class="fw-semibold">{{ server.name }}</div>
                <div class="small">{{ server.country }} · {{ server.city }}</div>
              </div>
              <span class="badge" :class="server.is_active ? 'bg-success' : 'bg-secondary'">
                {{ server.is_active ? "Работает" : "Отключён" }}
              </span>
            </div>
            <div class="vv-mono small text-muted">{{ server.ip_address }} · {{ server.protocol }}</div>
            <div v-if="isSuperuser && otpGood" class="mt-auto pt-1">
              <button class="vv-icon-btn" @click="onServerEditClick(server) "
                data-bs-toggle="modal" data-bs-target="#editServerModal">
                <i class="bi bi-pencil"></i>
              </button>
              <button class="vv-icon-btn vv-danger" @click="onServerRemoveClick(server)">
                <i class="bi bi-trash"></i>
              </button>
            </div>
          </div>
        </article>
      </div>
    </div>
    <div v-if="serversFiltered.length == 0" class="vv-card vv-empty mt-3">Серверов не найдено</div>

    <div class="modal fade" id="editServerModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content vv-card-accent">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактирование · {{ serverToEdit.name }}</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="small mb-2">Главная картинка</div>
            <div class="d-flex gap-3 align-items-center mb-3">
              <img :src="serverEditPictureUrl" style="width: 120px; height: 84px; object-fit: cover;" class="rounded border" alt="">
              <input class="form-control" type="file" accept="image/*" ref="serversEditPictureRef" @change="onServerEditPictureChange">
            </div>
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
            <div class="row g-2 mb-2">
              <div class="col">
                <div class="form-floating">
                  <input type="text" class="form-control vv-mono" id="editServerIp" v-model="serverToEdit.ip_address">
                  <label for="editServerIp">IP-адрес</label>
                </div>
              </div>
              <div class="col">
                <div class="form-floating">
                  <select class="form-select" id="editServerProtocol" v-model="serverToEdit.protocol">
                    <option value="vless">VLESS</option>
                    <option value="trojan">Trojan</option>
                    <option value="hysteria2">Hysteria2</option>
                  </select>
                  <label for="editServerProtocol">Протокол</label>
                </div>
              </div>
            </div>
            <div class="form-check">
              <input class="form-check-input" type="checkbox" id="editServerActive" v-model="serverToEdit.is_active">
              <label class="form-check-label" for="editServerActive">Работает</label>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button type="button" class="btn btn-primary px-4" data-bs-dismiss="modal" @click="onUpdateServer">Сохранить</button>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="serverPictureModal" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content overflow-hidden">
          <div class="modal-body p-2 text-center">
            <img :src="pictureToShow" class="img-fluid rounded-3" alt="">
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade vv-album" id="albumModal" tabindex="-1">
      <div class="modal-dialog modal-xl modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header border-0">
            <div>
              <h1 class="modal-title fs-5">Альбом: {{ albumServer.name }}</h1>
              <div class="vv-mono small text-muted">{{ albumServer.country }} · {{ albumServer.city }} · фото: {{ albumPhotos.length }}</div>
            </div>
            <button type="button" class="vv-round-btn ms-auto" data-bs-dismiss="modal" aria-label="Закрыть">
              <i class="bi bi-x-lg"></i>
            </button>
          </div>
          <div class="modal-body pt-0">
            <form @submit.prevent.stop="onAlbumPhotoAdd" v-if="isSuperuser && otpGood" class="vv-card p-3 mb-3">
              <div class="row g-2 align-items-center">
                <div class="col">
                  <input class="form-control" type="file" accept="image/*" ref="albumPictureRef" required>
                </div>
                <div class="col-auto">
                  <button class="btn btn-primary px-4"><i class="bi bi-upload"></i> Загрузить</button>
                </div>
              </div>
            </form>

            <div class="row g-3">
              <div class="col-sm-6 col-lg-4" v-for="photo in albumPhotos">
                <div class="vv-album-photo">
                  <img :src="photo.picture" alt="">
                  <button v-if="isSuperuser && otpGood" class="vv-icon-btn vv-danger" @click="onAlbumPhotoRemove(photo)">
                    <i class="bi bi-trash"></i>
                  </button>
                </div>
              </div>
            </div>
            <div v-if="albumPhotos.length == 0" class="vv-empty">Фото пока нет</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
    
</style>
