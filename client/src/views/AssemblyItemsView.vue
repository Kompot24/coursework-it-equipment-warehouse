<script setup>
import { computed, onBeforeMount, ref, watch } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
import { storeToRefs } from 'pinia';
import { useUserStore } from '@/stores/userStore';

const userStore = useUserStore();
const { isSuperuser, users } = storeToRefs(userStore);

const assemblyItems = ref([]);
const components = ref([]);
const buildRequests = ref([]);
const loading = ref(false);

const assemblyItemToAdd = ref({
  request: '',
  component: '',
  quantity: 1
});
const assemblyItemToEdit = ref({});

const filters = ref({
  id: '',
  request: '',
  component: '',
  quantity: '',
  user: ''
});

const page = ref(0);
const pageItemsCount = ref(15);

const paginatedItems = computed(() =>
  assemblyItems.value.slice(
    page.value * pageItemsCount.value,
    (page.value + 1) * pageItemsCount.value
  )
);

const pagesCount = computed(() =>
  Math.ceil(assemblyItems.value.length / pageItemsCount.value)
);

const exportUrl = computed(() => {
  const params = new URLSearchParams(filters.value);
  return `/api/assembly-items/export/?${params.toString()}`;
});

const stats = ref({
  count: 0,
  avg: 0,
  max: 0,
  min: 0
});

async function fetchStats() {
  const r = await axios.get('/api/assembly-items/stats/', {
    params: { ...filters.value }
  });
  stats.value = r.data;
}

async function fetchAssemblyItems() {
  loading.value = true;
  const r = await axios.get('/api/assembly-items/', {
    params: { ...filters.value }
  });
  assemblyItems.value = r.data;
  await fetchStats();
  loading.value = false;
}

async function fetchComponents() {
  const r = await axios.get('/api/components/');
  components.value = r.data;
}

async function fetchBuildRequests() {
  const r = await axios.get('/api/build-requests/');
  buildRequests.value = r.data;
}

let filterTimer = null;
watch(
  filters,
  () => {
    page.value = 0;
    clearTimeout(filterTimer);
    filterTimer = setTimeout(() => {
      fetchAssemblyItems();
    }, 250);
  },
  { deep: true }
);

function resetFilters() {
  filters.value = {
    id: '',
    request: '',
    component: '',
    quantity: '',
    user: ''
  };
}

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
  await fetchComponents();
  await fetchBuildRequests();
  await fetchAssemblyItems();
});

async function onAssemblyItemAdd() {
  await axios.post('/api/assembly-items/', assemblyItemToAdd.value);
  assemblyItemToAdd.value = {
    request: '',
    component: '',
    quantity: 1
  };
  await fetchAssemblyItems();
}

async function onRemoveClick(item) {
  await axios.delete(`/api/assembly-items/${item.id}/`);
  await fetchAssemblyItems();
}

function onEditClick(item) {
  assemblyItemToEdit.value = { ...item };
}

async function onUpdateAssemblyItem() {
  const payload = {
    request: assemblyItemToEdit.value.request,
    component: assemblyItemToEdit.value.component,
    quantity: assemblyItemToEdit.value.quantity
  };

  await axios.patch(`/api/assembly-items/${assemblyItemToEdit.value.id}/`, payload);
  await fetchAssemblyItems();
}
</script>

<template>
  <div class="container py-4">
    <h4 class="mb-3">Добавить деталь в сборку</h4>
    <form @submit.prevent.stop="onAssemblyItemAdd">
      <div class="row g-3">
        <div class="col-md-5">
          <div class="form-floating">
            <select class="form-select" id="reqSelect" v-model="assemblyItemToAdd.request" required>
              <option :value="req.id" v-for="req in buildRequests" :key="req.id">
                Заявка #{{ req.id }} ({{ req.target_workload }})
              </option>
            </select>
            <label for="reqSelect">Заявка на сборку</label>
          </div>
        </div>

        <div class="col-md-5">
          <div class="form-floating">
            <select class="form-select" id="compSelect" v-model="assemblyItemToAdd.component" required>
              <option :value="c.id" v-for="c in components" :key="c.id">{{ c.model_name }}</option>
            </select>
            <label for="compSelect">Компонент</label>
          </div>
        </div>

        <div class="col-md-2">
          <div class="form-floating">
            <input type="number" class="form-control" id="quantityAdd" v-model="assemblyItemToAdd.quantity" min="1" required />
            <label for="quantityAdd">Количество</label>
          </div>
        </div>

        <div class="col-12">
          <button class="btn btn-primary" type="submit">Добавить</button>
        </div>
      </div>
    </form>

    <div class="d-flex justify-content-between align-items-center my-4">
      <h4 class="mb-0">Детали сборок</h4>
      <div class="d-flex gap-2">
        <a :href="exportUrl" class="btn btn-success btn-sm">
          <i class="bi bi-file-earmark-excel me-1"></i>Сохранить в Excel
        </a>
        <button class="btn btn-outline-secondary btn-sm" @click="resetFilters">
          Сбросить фильтры
        </button>
      </div>
    </div>

    <div class="row g-2 mb-3">
      <div class="col-md-3">
        <div class="border rounded p-2 bg-light text-center">
          <div class="text-muted small">Всего записей</div>
          <div class="fw-bold fs-5">{{ stats.count ?? 0 }}</div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border rounded p-2 bg-light text-center">
          <div class="text-muted small">Среднее значение</div>
          <div class="fw-bold fs-5">{{ stats.avg ? stats.avg.toFixed(2) : 0 }}</div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border rounded p-2 bg-light text-center">
          <div class="text-muted small">Максимум</div>
          <div class="fw-bold fs-5">{{ stats.max ?? 0 }}</div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="border rounded p-2 bg-light text-center">
          <div class="text-muted small">Минимум</div>
          <div class="fw-bold fs-5">{{ stats.min ?? 0 }}</div>
        </div>
      </div>
    </div>

    <table class="table table-hover table-bordered align-middle">
      <thead class="table-light">
        <tr>
          <th>ID</th>
          <th>Заявка</th>
          <th>Компонент</th>
          <th>Количество</th>
          <th v-if="isSuperuser">Пользователь</th>
          <th>Действия</th>
        </tr>
        <tr>
          <th style="width: 80px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID" v-model="filters.id" />
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.request">
              <option value="">Все заявки</option>
              <option v-for="req in buildRequests" :key="req.id" :value="req.id">
                Заявка #{{ req.id }} ({{ req.target_workload }})
              </option>
            </select>
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.component">
              <option value="">Все компоненты</option>
              <option v-for="c in components" :key="c.id" :value="c.id">{{ c.model_name }}</option>
            </select>
          </th>
          <th style="width: 110px;">
            <input type="number" class="form-control form-control-sm" placeholder="Кол-во" v-model="filters.quantity" />
          </th>
          <th v-if="isSuperuser">
            <select class="form-select form-select-sm" v-model="filters.user">
              <option value="">Все</option>
              <option v-for="u in users" :key="u.id" :value="u.id">{{ u.username }}</option>
            </select>
          </th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading">
          <td :colspan="isSuperuser ? 6 : 5" class="text-center text-muted">Загрузка данных...</td>
        </tr>
        <tr v-else v-for="item in paginatedItems" :key="item.id">
          <td>{{ item.id }}</td>
          <td>Заявка #{{ item.request }} ({{ item.request_instance?.target_workload ?? item.request }})</td>
          <td><strong>{{ item.component_instance?.model_name ?? item.component }}</strong></td>
          <td>{{ item.quantity }} шт.</td>
          <td v-if="isSuperuser">{{ item.user_instance?.username ?? '—' }}</td>
          <td class="text-nowrap">
            <button
              class="btn btn-sm btn-success me-1"
              data-bs-toggle="modal"
              data-bs-target="#editAssemblyItemModal"
              @click="onEditClick(item)"
              title="Редактировать"
            >
              <i class="bi bi-pen-fill"></i>
            </button>
            <button class="btn btn-sm btn-danger" @click="onRemoveClick(item)" title="Удалить">
              <i class="bi bi-x"></i>
            </button>
          </td>
        </tr>
      </tbody>
    </table>

    <nav v-if="pagesCount > 1" aria-label="Навигация по страницам">
      <ul class="pagination justify-content-center">
        <li class="page-item" :class="{ disabled: page <= 0 }">
          <button class="page-link" @click="page -= 1">Назад</button>
        </li>
        <li class="page-item disabled">
          <span class="page-link">Стр. {{ page + 1 }} из {{ pagesCount }}</span>
        </li>
        <li class="page-item" :class="{ disabled: page >= pagesCount - 1 }">
          <button class="page-link" @click="page += 1">Вперёд</button>
        </li>
      </ul>
    </nav>

    <div class="modal fade" id="editAssemblyItemModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактировать деталь сборки</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row g-3">
              <div class="col-12">
                <div class="form-floating">
                  <select class="form-select" id="editReqSelect" v-model="assemblyItemToEdit.request" required>
                    <option :value="req.id" v-for="req in buildRequests" :key="req.id">
                      Заявка #{{ req.id }} ({{ req.target_workload }})
                    </option>
                  </select>
                  <label for="editReqSelect">Заявка на сборку</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <select class="form-select" id="editCompSelect" v-model="assemblyItemToEdit.component" required>
                    <option :value="c.id" v-for="c in components" :key="c.id">{{ c.model_name }}</option>
                  </select>
                  <label for="editCompSelect">Компонент</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <input type="number" class="form-control" id="editQuantityInput" v-model="assemblyItemToEdit.quantity" min="1" required />
                  <label for="editQuantityInput">Количество</label>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateAssemblyItem">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>