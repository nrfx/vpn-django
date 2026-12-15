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
  <header class="vv-header">
    <nav class="navbar navbar-expand-lg">
      <div class="container-fluid vv-page py-0">
        <router-link class="vv-brand me-4" to="/">
          <svg width="26" height="26" viewBox="0 0 28 28" fill="none" stroke="#3F7A12" stroke-width="2" stroke-linejoin="round"><path d="M14 3 L6 14 H10 L4 23 H24 L18 14 H22 Z"/><path d="M14 23 V26"/></svg>
          VVULTURA
        </router-link>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNavDropdown"
          aria-controls="navbarNavDropdown" aria-expanded="false" aria-label="Toggle navigation">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse justify-content-between" id="navbarNavDropdown">
          <ul class="navbar-nav vv-nav">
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
          </ul>
          <div class="d-flex flex-wrap align-items-center gap-2 py-2 py-lg-0">
            <button v-if="isSuperuser" class="vv-pill" :class="otpGood ? 'vv-pill-ok' : 'vv-pill-warn'"
              data-bs-toggle="modal" data-bs-target="#otpModal">
              <i class="bi" :class="otpGood ? 'bi-shield-check' : 'bi-shield-lock'"></i>
              {{ otpGood ? "2FA активна" : "Подтвердить 2FA" }}
            </button>
            <a v-if="isSuperuser" class="btn vv-btn-ghost" href="/admin">
              <i class="bi bi-shield"></i> Админка
            </a>
            <div v-if="isAutenticated" class="vv-user">
              <span class="vv-avatar">{{ userName.charAt(0).toUpperCase() }}</span>
              <span>
                <div class="vv-user-name">{{ userName }}</div>
                <div class="vv-user-role" :class="{ 'vv-super': isSuperuser }">
                  {{ isSuperuser ? "superuser" : "пользователь" }}
                </div>
              </span>
            </div>
            <button v-if="isAutenticated" class="btn vv-btn-ghost" @click="onLogoutButtonClick">
              <i class="bi bi-box-arrow-right"></i> Выйти
            </button>
            <router-link v-else class="btn btn-primary px-4" to="/login">Войти</router-link>
          </div>
        </div>
      </div>
    </nav>
  </header>

  <div class="modal fade" id="otpModal" tabindex="-1">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-body p-4">
          <div class="d-flex justify-content-between align-items-start">
            <div class="vv-eyebrow">ДВОЙНАЯ АУТЕНТИФИКАЦИЯ</div>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <h2 class="mt-2 mb-1 fs-3">Код подтверждения</h2>
          <p class="text-muted">Введите 6-значный код из приложения-аутентификатора.</p>

          <button class="btn btn-outline-secondary mb-3" @click="onShowQrClick">
            <i class="bi bi-qr-code"></i> Показать QR-код
          </button>
          <div v-if="otpUrl" class="text-center mb-3">
            <QrcodeVue :value="otpUrl" :size="200" />
          </div>

          <form @submit.prevent.stop="onOtpSubmit">
            <input type="text" class="form-control vv-otp-input mb-3" placeholder="000000"
              v-model="otpCode" maxlength="6" required>
            <div class="vv-note mb-3">
              <i class="bi bi-clock" style="color: #8F5D00;"></i>
              <span>После подтверждения редактирование данных будет открыто на <b>5 минут</b>. Потом код попросят снова.</span>
            </div>
            <button class="btn btn-primary w-100 py-2">Подтвердить</button>
          </form>

          <div v-if="otpError" class="text-danger mt-2">Неверный код</div>
          <div v-if="otpGood" class="mt-2" style="color: #3F7A12;">2FA подтверждена</div>
        </div>
      </div>
    </div>
  </div>

  <router-view/>
</template>

<style scoped></style>
