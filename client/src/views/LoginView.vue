<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useUserStore } from '@/stores/userStore';

const router = useRouter();
const userStore = useUserStore();

const username = ref('');
const password = ref('');
const errorMessage = ref('');
const loading = ref(false);

async function onLoginSubmit() {
  errorMessage.value = '';
  loading.value = true;
  try {
    await userStore.login(username.value, password.value);
    router.push('/');
  } catch (err) {
    errorMessage.value = err.response?.data?.detail || 'Ошибка авторизации. Проверьте логин и пароль.';
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="container py-5">
    <div class="row justify-content-center">
      <div class="col-md-5 col-lg-4">
        <div class="card shadow-sm">
          <div class="card-body p-4">
            <h4 class="card-title text-center mb-4">Вход в систему</h4>

            <div v-if="errorMessage" class="alert alert-danger py-2">
              {{ errorMessage }}
            </div>

            <form @submit.prevent="onLoginSubmit">
              <div class="form-floating mb-3">
                <input
                  type="text"
                  class="form-control"
                  id="loginUsername"
                  v-model="username"
                  placeholder="Логин"
                  required
                />
                <label for="loginUsername">Логин</label>
              </div>

              <div class="form-floating mb-4">
                <input
                  type="password"
                  class="form-control"
                  id="loginPassword"
                  v-model="password"
                  placeholder="Пароль"
                  required
                />
                <label for="loginPassword">Пароль</label>
              </div>

              <button class="btn btn-primary w-100" type="submit" :disabled="loading">
                {{ loading ? 'Вход...' : 'Войти' }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>