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
    <div class="container-fluid">
        <div class="d-flex justify-content-center">
            <div class="col-4 mb-3">
                <h1>Вход</h1>
                <form @submit.prevent.stop="onLoginButtonClick">
                    <div class="mb-3">
                        Войдите, чтобы управлять подписками и ключами.
                    </div>
                    <div class="mb-3">
                        <label for="loginUsername" class="form-label">Логин</label>
                        <input v-model="username" type="text" class="form-control" required>
                    </div>
                    <div class="mb-3">
                        <label for="loginPassword" class="form-label">Пароль</label>
                        <input v-model="password" type="password" class="form-control" required>
                    </div>
                    <button type="submit" class="btn btn-primary">Войти</button>
                </form>
            </div>
        </div>
    </div>
</template>

<style>

</style>