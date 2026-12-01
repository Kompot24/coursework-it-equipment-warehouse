<script setup>
import { useRouter } from 'vue-router';
import { useUserStore } from '@/stores/userStore';

const router = useRouter();
const userStore = useUserStore();

async function onLogoutClick() {
  await userStore.logout();
  router.push('/login');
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

          <ul class="navbar-nav ms-auto">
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
  </div>
</template>