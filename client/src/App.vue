<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { Modal } from 'bootstrap';
import { useUserStore } from '@/stores/userStore';

const router = useRouter();
const userStore = useUserStore();

const otpCode = ref('');
const otpError = ref('');
const otpLoading = ref(false);

async function onLogoutClick() {
  await userStore.logout();
  router.push('/login');
}

async function openOtpModal() {
  otpCode.value = '';
  otpError.value = '';
  await userStore.fetchOtpStatus();
  const modalEl = document.getElementById('otpModal');
  Modal.getOrCreateInstance(modalEl).show();
}

async function onVerifyOtpSubmit() {
  otpError.value = '';
  otpLoading.value = true;
  try {
    const ok = await userStore.verifyOtp(otpCode.value);
    if (ok) {
      const modalEl = document.getElementById('otpModal');
      Modal.getInstance(modalEl)?.hide();
      otpCode.value = '';
    } else {
      otpError.value = 'Неверный код подтверждения';
    }
  } catch (err) {
    otpError.value = 'Неверный одноразовый код';
  } finally {
    otpLoading.value = false;
  }
}
</script>

<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
      <div class="container">
        <span class="navbar-brand">IT-Склад ПК</span>

        <button
          class="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#navbarNavDropdown"
          aria-controls="navbarNavDropdown"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span class="navbar-toggler-icon"></span>
        </button>

        <div class="collapse navbar-collapse justify-content-between" id="navbarNavDropdown">
          <ul class="navbar-nav" v-if="userStore.isAuthenticated">
            <li class="nav-item">
              <router-link to="/components" class="nav-link" active-class="active">Компоненты</router-link>
            </li>
            <li class="nav-item">
              <router-link to="/categories" class="nav-link" active-class="active">Категории</router-link>
            </li>
            <li class="nav-item">
              <router-link to="/build-requests" class="nav-link" active-class="active">Заявки на сборку</router-link>
            </li>
            <li class="nav-item">
              <router-link to="/assembly-items" class="nav-link" active-class="active">Детали сборок</router-link>
            </li>
            <li class="nav-item">
              <router-link to="/handover-acts" class="nav-link" active-class="active">Акты выдачи</router-link>
            </li>
          </ul>

          <ul class="navbar-nav ms-auto align-items-center gap-2">
            <li class="nav-item" v-if="userStore.isAuthenticated">
              <button
                v-if="userStore.otpGood"
                type="button"
                class="btn btn-sm btn-outline-success"
                @click="openOtpModal"
              >
                <i class="bi bi-shield-check me-1"></i>2FA активна
              </button>
              <button
                v-else
                type="button"
                class="btn btn-sm btn-warning"
                @click="openOtpModal"
              >
                <i class="bi bi-shield-lock me-1"></i>Подтвердить 2FA
              </button>
            </li>

            <li class="nav-item dropdown" v-if="userStore.isAuthenticated">
              <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                <i class="bi bi-person-circle me-1"></i>{{ userStore.username }}
              </a>
              <ul class="dropdown-menu dropdown-menu-end">
                <li><a class="dropdown-item" href="/admin">Админка</a></li>
                <li><hr class="dropdown-divider" /></li>
                <li>
                  <button class="dropdown-item text-danger" type="button" @click="onLogoutClick">
                    Выйти
                  </button>
                </li>
              </ul>
            </li>

            <li class="nav-item" v-else>
              <router-link to="/login" class="nav-link" active-class="active">Войти</router-link>
            </li>
          </ul>
        </div>
      </div>
    </nav>

    <main>
      <router-view />
    </main>

    <div class="modal fade" id="otpModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Двухфакторная аутентификация</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <form @submit.prevent="onVerifyOtpSubmit">
            <div class="modal-body">
              <div class="alert alert-secondary small mb-3">
                <div><strong>Ключ для аутентификатора:</strong></div>
                <code class="user-select-all fs-6">{{ userStore.otpKey }}</code>
                <div class="text-muted mt-1">
                  Добавьте этот ключ в Google Authenticator.
                </div>
              </div>

              <div v-if="otpError" class="alert alert-danger py-2">
                {{ otpError }}
              </div>

              <div class="form-floating">
                <input
                  type="text"
                  class="form-control"
                  id="otpCodeInput"
                  v-model="otpCode"
                  placeholder="000000"
                  maxlength="6"
                  required
                />
                <label for="otpCodeInput">6-значный одноразовый код</label>
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
              <button type="submit" class="btn btn-primary" :disabled="otpLoading">
                {{ otpLoading ? 'Проверка...' : 'Подтвердить' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>