import { defineStore } from "pinia";
import { ref } from "vue";
import axios from "axios";
import Cookies from "js-cookie";


const useProfileStore = defineStore('profile', () => {
    const isAutenticated = ref(false);
    const isSuperuser = ref(false);
    const userName = ref('');

    async function fetchMe() {
        const r = await axios.get("/api/profile/me/")
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken")
        console.log(r.data)
        isAutenticated.value = r.data.is_authenticated;
        isSuperuser.value = r.data.is_authenticated ? r.data.is_superuser : false;
        userName.value = r.data.is_authenticated ? r.data.username : '';
    }

    async function logout() {
        await axios.post("/api/profile/logout/")
        await fetchMe()
    }

    async function login(username, password) {
        await axios.post("/api/profile/login/", {
            username: username,
            password: password,
        })
        await fetchMe()
    }

    return { isAutenticated, userName, isSuperuser, fetchMe, logout, login }
});

export default useProfileStore;