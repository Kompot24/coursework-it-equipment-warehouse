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

  const otpGood = ref(false);
  const otpKey = ref('');

  function syncCsrfToken() {
    const token = Cookies.get('csrftoken');
    if (token) {
      axios.defaults.headers.common['X-CSRFToken'] = token;
    }
  }

  async function fetchOtpStatus() {
    if (!isAuthenticated.value) {
      otpGood.value = false;
      otpKey.value = '';
      return;
    }
    const r = await axios.get('/api/user-profile/otp-status/');
    otpGood.value = r.data.otp_good;
    otpKey.value = r.data.otp_key;
  }

  async function verifyOtp(code) {
    syncCsrfToken();
    const r = await axios.post('/api/user-profile/otp-login/', { key: code });
    otpGood.value = r.data.success;
    return r.data.success;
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

    if (isAuthenticated.value) {
      await fetchOtpStatus();
    }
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
    otpGood.value = false;
    otpKey.value = '';
    syncCsrfToken();
  }

  axios.interceptors.response.use(
    response => response,
    error => {
      if (error.response?.status === 403 && isAuthenticated.value) {
        otpGood.value = false;
        alert(error.response.data?.detail || 'Для редактирования необходимо подтвердить 2FA.');
      }
      return Promise.reject(error);
    }
  );

  return {
    isAuthenticated,
    isSuperuser,
    username,
    userId,
    users,
    isLoaded,
    otpGood,
    otpKey,
    fetchUserInfo,
    fetchOtpStatus,
    verifyOtp,
    login,
    logout
  };
});