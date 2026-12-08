<script setup>
import { onBeforeMount } from "vue";
import { storeToRefs } from "pinia";
import useProfileStore from "./stores/profileStore";

const profileStore = useProfileStore();
const {
  isAutenticated, userName, isSuperuser
} = storeToRefs(profileStore);

async function onLogoutButtonClick() {
  await profileStore.logout();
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
            Авторизован: {{ userName }}
            <button v-if="isAutenticated" class="btn btn-outline-success" @click="onLogoutButtonClick">Выйти</button>
            <router-link v-else class="btn btn-outline-success" to="/login">Войти</router-link>
          </div>
        </div>
      </div>
    </nav>
  </div>
  <div class="container-fluid">
    <router-view/>
  </div>
</template>

<style scoped></style>