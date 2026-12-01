import { defineStore } from 'pinia';
import { ref } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';

export const useUserStore = defineStore('user', () => {
  const isAuthenticated = ref(false);
  const isSuperuser = ref(false);
  const username = ref('');
  const userId = ref(null);
  const users = ref([]);
  const isLoaded = ref(false);

  function syncCsrfToken() {
    const token = Cookies.get('csrftoken');
    if (token) {
      axios.defaults.headers.common['X-CSRFToken'] = token;
    }
  }

  async function fetchUserInfo() {
    syncCsrfToken();
    const r = await axios.get('/api/user-info/');
    isAuthenticated.value = r.data.is_authenticated;
    isSuperuser.value = r.data.is_superuser;
    username.value = r.data.username || '';
    userId.value = r.data.id || null;
    users.value = r.data.users || [];
    isLoaded.value = true;
    syncCsrfToken();
  }

  async function login(loginUsername, password) {
    syncCsrfToken();
    await axios.post('/api/login/', {
      username: loginUsername,
      password: password
    });
    await fetchUserInfo();
  }

  async function logout() {
    syncCsrfToken();
    await axios.post('/api/logout/');
    isAuthenticated.value = false;
    isSuperuser.value = false;
    username.value = '';
    userId.value = null;
    users.value = [];
    syncCsrfToken();
  }

  return {
    isAuthenticated,
    isSuperuser,
    username,
    userId,
    users,
    isLoaded,
    fetchUserInfo,
    login,
    logout
  };
});