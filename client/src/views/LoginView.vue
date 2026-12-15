<script setup>
import {ref} from "vue";
import { useRouter } from "vue-router";
import useProfileStore from "../stores/profileStore";

const profileStore = useProfileStore();
const router = useRouter();
const username = ref('');
const password = ref('');

async function onLoginButtonClick() {
  await profileStore.login(username.value, password.value);
  if (profileStore.isAutenticated) {
    router.push('/');
  }
}

</script>

<template>
    <div class="vv-page d-flex justify-content-center">
        <section class="vv-card p-4 p-md-5 w-100" style="max-width: 460px;">
            <div class="vv-mono text-muted small">ЛИЧНЫЙ КАБИНЕТ</div>
            <h1 class="vv-title mt-2">Вход</h1>
            <p class="text-muted mt-2">Войдите, чтобы управлять подписками и ключами.</p>
            <form @submit.prevent.stop="onLoginButtonClick" class="mt-4">
                <div class="mb-3">
                    <label for="loginUsername" class="form-label small">Логин</label>
                    <input v-model="username" type="text" class="form-control py-2" id="loginUsername" required>
                </div>
                <div class="mb-4">
                    <label for="loginPassword" class="form-label small">Пароль</label>
                    <input v-model="password" type="password" class="form-control py-2" id="loginPassword" required>
                </div>
                <button type="submit" class="btn btn-primary w-100 py-2">Войти</button>
            </form>
        </section>
    </div>
</template>

<style>

</style>