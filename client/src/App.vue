<script setup>
import { onBeforeMount, ref, watch } from "vue";
import { storeToRefs } from "pinia";
import { useRoute } from "vue-router";
import axios from "axios";
import QrcodeVue from "qrcode.vue";
import useProfileStore from "./stores/profileStore";

const profileStore = useProfileStore();
const {
  isAutenticated, userName, isSuperuser, otpGood
} = storeToRefs(profileStore);

const otpUrl = ref("");
const otpCode = ref("");
const otpError = ref(false);
const route = useRoute();

watch(() => route.path, () => {
  profileStore.fetchMe();
});

async function onLogoutButtonClick() {
  await profileStore.logout();
}

async function onShowQrClick() {
  const r = await axios.get("/api/profile/otp-url/");
  otpUrl.value = r.data.url;
}

async function onOtpSubmit() {
  const success = await profileStore.otpLogin(otpCode.value);
  otpError.value = !success;
  otpCode.value = "";
}

onBeforeMount(() => {
  profileStore.fetchMe();
});
</script>

<template>
  <div class="container-fluid">
    <nav class="navbar navbar-expand-lg bg-body-tertiary">
      <div class="container-fluid">
        <router-link class="navbar-brand" to="/">vvultura VPN</router-link>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNavDropdown"
          aria-controls="navbarNavDropdown" aria-expanded="false" aria-label="Toggle navigation">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse w-100 justify-content-between" id="navbarNavDropdown">
          <ul class="navbar-nav">
            <li class="nav-item">
              <router-link class="nav-link" to="/subscriptions">Подписки</router-link>
            </li>
            <li class="nav-item" v-if="isSuperuser">
              <router-link class="nav-link" to="/clients">Клиенты</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/tariffs">Тарифы</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/servers">Серверы</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/payments">Платежи</router-link>
            </li>
            <li class="nav-item dropdown" v-if="isSuperuser">
              <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown"
                aria-expanded="false">
                Пользователь
              </a>
              <ul class="dropdown-menu">
                <li><a class="dropdown-item" href="/admin">Админ панель</a></li>
              </ul>
            </li>
          </ul>
          <div role="search">
              <button v-if="isSuperuser" class="btn me-2" :class="otpGood ? 'btn-success' : 'btn-warning'"
                data-bs-toggle="modal" data-bs-target="#otpModal">
                {{ otpGood ? "2FA активна" : "Подтвердить 2FA" }}
              </button>
            Авторизован: {{ userName }}
            <button v-if="isAutenticated" class="btn btn-outline-success" @click="onLogoutButtonClick">Выйти</button>
            <router-link v-else class="btn btn-outline-success" to="/login">Войти</router-link>
          </div>
        </div>
      </div>
    </nav>
  </div>

  <div class="modal fade" id="otpModal" tabindex="-1">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Двухфакторная аутентификация</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <button class="btn btn-outline-secondary mb-2" @click="onShowQrClick">Показать QR-код</button>
          <div v-if="otpUrl" class="text-center mb-2">
            <QrcodeVue :value="otpUrl" :size="200" />
          </div>

          <form @submit.prevent.stop="onOtpSubmit">
            <input type="text" class="form-control mb-2" placeholder="Код из приложения"
              v-model="otpCode" maxlength="6" required>
            <button class="btn btn-primary">Подтвердить</button>
          </form>

          <div v-if="otpError" class="text-danger mt-2">Неверный код</div>
          <div v-if="otpGood" class="text-success mt-2">2FA подтверждена</div>
        </div>
      </div>
    </div>
  </div>

  <div class="container-fluid">
    <router-view/>
  </div>
</template>

<style scoped></style>