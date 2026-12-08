<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';

const typeLabels = {
  assembly: 'Сборка',
  upgrade: 'Апгрейд'
};

const statusLabels = {
  pending: 'Ожидает',
  in_progress: 'В сборке',
  completed: 'Готово',
  cancelled: 'Отменено'
};

const buildRequests = ref([]);
const buildRequestToAdd = ref({
  employee: 1,
  target_workload: '',
  request_type: 'assembly',
  status: 'pending',
  comment: ''
});

const buildRequestToEdit = ref({});
const loading = ref(false);

const selectedUserId = ref('');
const userInfo = ref({
  is_authenticated: false,
  is_superuser: false,
  users: []
});

const filters = ref({
  id: '',
  target_workload: '',
  employee: '',
  request_type: '',
  status: '',
  comment: ''
});

let filterTimer = null;
function onFilterInput() {
  clearTimeout(filterTimer);
  filterTimer = setTimeout(() => {
    fetchBuildRequests();
  }, 300);
}

function resetFilters() {
  selectedUserId.value = '';
  filters.value = {
    id: '',
    target_workload: '',
    employee: '',
    request_type: '',
    status: '',
    comment: ''
  };
  fetchBuildRequests();
}

function buildFilterParams() {
  const params = {};
  if (selectedUserId.value) {
    params.user = selectedUserId.value;
  }
  for (const [key, val] of Object.entries(filters.value)) {
    if (val !== '' && val !== null) {
      params[key] = val;
    }
  }
  return params;
}

const usersById = computed(() =>
  Object.fromEntries((userInfo.value.users || []).map(u => [u.id, u.username]))
);

const stats = ref({
  count: 0,
  avg: 0,
  max: 0,
  min: 0
});

async function fetchStats() {
  const r = await axios.get('/api/build-requests/stats/', { params: buildFilterParams() });
  stats.value = r.data;
}

async function fetchBuildRequests() {
  loading.value = true;
  const r = await axios.get('/api/build-requests/', { params: buildFilterParams() });
  buildRequests.value = r.data;
  await fetchStats();
  loading.value = false;
}

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
  await fetchUserInfo();
  await fetchBuildRequests();
});

async function onBuildRequestAdd() {
  await axios.post('/api/build-requests/', buildRequestToAdd.value);
  buildRequestToAdd.value = {
    employee: 1,
    target_workload: '',
    request_type: 'assembly',
    status: 'pending',
    comment: ''
  };
  await fetchBuildRequests();
}

async function onRemoveClick(item) {
  await axios.delete(`/api/build-requests/${item.id}/`);
  await fetchBuildRequests();
}

function onEditClick(item) {
  buildRequestToEdit.value = { ...item };
}

async function onUpdateBuildRequest() {
  const payload = { ...buildRequestToEdit.value };
  const id = payload.id;
  delete payload.id;

  await axios.put(`/api/build-requests/${id}/`, payload);
  await fetchBuildRequests();
}

async function fetchUserInfo() {
  const r = await axios.get('/api/user-info/');
  userInfo.value = r.data;
}

async function exportToExcel() {
  const r = await axios.get('/api/build-requests/export/', {
    params: buildFilterParams(),
    responseType: 'blob'
  });

  const url = window.URL.createObjectURL(new Blob([r.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', 'build-requests.xlsx');
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}
</script>

<template>
  <div class="container py-4">
    <h4 class="mb-3">Создать заявку на сборку</h4>
    <form @submit.prevent.stop="onBuildRequestAdd">
      <div class="row g-3">
        <div class="col-md-4">
          <div class="form-floating">
            <input type="text" class="form-control" id="workloadInput" v-model="buildRequestToAdd.target_workload" required />
            <label for="workloadInput">Под какие цели</label>
          </div>
        </div>

        <div class="col-md-3">
          <div class="form-floating">
            <input type="number" class="form-control" id="employeeInput" v-model="buildRequestToAdd.employee" min="1" required />
            <label for="employeeInput">ID сотрудника</label>
          </div>
        </div>

        <div class="col-md-2">
          <div class="form-floating">
            <select class="form-select" id="typeSelect" v-model="buildRequestToAdd.request_type" required>
              <option value="assembly">Сборка</option>
              <option value="upgrade">Апгрейд</option>
            </select>
            <label for="typeSelect">Тип заявки</label>
          </div>
        </div>

        <div class="col-md-3">
          <div class="form-floating">
            <select class="form-select" id="statusSelect" v-model="buildRequestToAdd.status" required>
              <option value="pending">Ожидает</option>
              <option value="in_progress">В сборке</option>
              <option value="completed">Готово</option>
              <option value="cancelled">Отменено</option>
            </select>
            <label for="statusSelect">Статус</label>
          </div>
        </div>

        <div class="col-12">
          <div class="form-floating">
            <input type="text" class="form-control" id="commentInput" v-model="buildRequestToAdd.comment" />
            <label for="commentInput">Комментарий к заявке</label>
          </div>
        </div>

        <div class="col-12">
          <button class="btn btn-primary" type="submit">Добавить</button>
        </div>
      </div>
    </form>

    <div class="d-flex justify-content-between align-items-center my-4">
      <h4 class="mb-0">Компоненты на складе</h4>
      <div class="d-flex gap-2">
        <button class="btn btn-success btn-sm" @click="exportToExcel">
          <i class="bi bi-file-earmark-excel me-1"></i>Сохранить в Excel
        </button>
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
          <th>Назначение</th>
          <th>ID сотрудника</th>
          <th>Тип</th>
          <th>Статус</th>
          <th>Комментарий</th>
          <th v-if="userInfo.is_superuser">Пользователь</th>
        </tr>
        <tr>
          <th style="width: 80px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID" v-model="filters.id" @input="onFilterInput" />
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Назначение..." v-model="filters.target_workload" @input="onFilterInput" />
          </th>
          <th style="width: 110px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID сотр." v-model="filters.employee" @input="onFilterInput" />
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.request_type" @change="fetchBuildRequests">
              <option value="">Все</option>
              <option value="assembly">Сборка</option>
              <option value="upgrade">Апгрейд</option>
            </select>
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.status" @change="fetchBuildRequests">
              <option value="">Все</option>
              <option value="pending">Ожидает</option>
              <option value="in_progress">В сборке</option>
              <option value="completed">Готово</option>
              <option value="cancelled">Отменено</option>
            </select>
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Комментарий..." v-model="filters.comment" @input="onFilterInput" />
          </th>
          <th v-if="userInfo.is_superuser">
            <select class="form-select form-select-sm" v-model="selectedUserId" @change="fetchBuildRequests">
              <option value="">Все</option>
              <option v-for="u in userInfo.users" :key="u.id" :value="u.id">{{ u.username }}</option>
            </select>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading">
          <td :colspan="userInfo.is_superuser ? 7 : 6" class="text-center text-muted">Загрузка данных...</td>
        </tr>
        <tr v-else v-for="item in buildRequests" :key="item.id">
          <td>{{ item.id }}</td>
          <td><strong>{{ item.target_workload }}</strong></td>
          <td>{{ item.employee }}</td>
          <td>{{ typeLabels[item.request_type] ?? item.request_type }}</td>
          <td>{{ statusLabels[item.status] ?? item.status }}</td>
          <td>{{ item.comment }}</td>
          <td v-if="userInfo.is_superuser">{{ usersById[item.user] ?? item.user ?? '—' }}</td>
        </tr>
      </tbody>
    </table>

    <h4 class="my-4">Управление заявками</h4>
    <div
      v-for="item in buildRequests"
      :key="item.id"
      class="d-flex align-items-center justify-content-between border p-2 mb-2 rounded bg-light"
    >
      <div>
        <strong>Заявка #{{ item.id }}: {{ item.target_workload }}</strong>
        <span class="text-muted ms-2"> (Статус: {{ statusLabels[item.status] ?? item.status }}, Сотрудник ID: {{ item.employee }}) </span>
      </div>

      <div class="d-flex gap-2">
        <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#editBuildRequestModal" @click="onEditClick(item)">
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>

    <div class="modal fade" id="editBuildRequestModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактировать заявку</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row g-3">
              <div class="col-12">
                <div class="form-floating">
                  <input type="text" class="form-control" id="editWorkload" v-model="buildRequestToEdit.target_workload" required />
                  <label for="editWorkload">Назначение</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <input type="number" class="form-control" id="editEmployee" v-model="buildRequestToEdit.employee" min="1" required />
                  <label for="editEmployee">ID сотрудника</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <select class="form-select" id="editType" v-model="buildRequestToEdit.request_type" required>
                    <option value="assembly">Сборка</option>
                    <option value="upgrade">Апгрейд</option>
                  </select>
                  <label for="editType">Тип заявки</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <select class="form-select" id="editStatusSelect" v-model="buildRequestToEdit.status" required>
                    <option value="pending">Ожидает</option>
                    <option value="in_progress">В сборке</option>
                    <option value="completed">Готово</option>
                    <option value="cancelled">Отменено</option>
                  </select>
                  <label for="editStatusSelect">Статус</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <input type="text" class="form-control" id="editComment" v-model="buildRequestToEdit.comment" />
                  <label for="editComment">Комментарий</label>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateBuildRequest">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>