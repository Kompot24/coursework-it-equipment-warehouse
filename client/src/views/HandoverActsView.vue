<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';

const handoverActs = ref([]);
const handoverActToAdd = ref({
  request: '',
  receiver_user: 1,
  issuer_user: 1,
  inventory_tag: '',
  workplace_location: ''
});

const buildRequests = ref([]);
const handoverActToEdit = ref({});
const loading = ref(false);

const selectedUserId = ref('');
const userInfo = ref({
  is_authenticated: false,
  is_superuser: false,
  users: []
});

const filters = ref({
  id: '',
  inventory_tag: '',
  workplace_location: '',
  request: '',
  receiver_user: '',
  issuer_user: ''
});

let filterTimer = null;
function onFilterInput() {
  clearTimeout(filterTimer);
  filterTimer = setTimeout(() => {
    fetchHandoverActs();
  }, 300);
}

function resetFilters() {
  selectedUserId.value = '';
  filters.value = {
    id: '',
    inventory_tag: '',
    workplace_location: '',
    request: '',
    receiver_user: '',
    issuer_user: ''
  };
  fetchHandoverActs();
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
  const r = await axios.get('/api/handover-acts/stats/', { params: buildFilterParams() });
  stats.value = r.data;
}

async function fetchHandoverActs() {
  loading.value = true;
  const r = await axios.get('/api/handover-acts/', { params: buildFilterParams() });
  handoverActs.value = r.data;
  await fetchStats();
  loading.value = false;
}

async function fetchBuildRequests() {
  const r = await axios.get('/api/build-requests/');
  buildRequests.value = r.data;
}

const requestsById = computed(() =>
  Object.fromEntries(buildRequests.value.map(req => [req.id, req.target_workload]))
);

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
  await fetchUserInfo();
  await fetchBuildRequests();
  await fetchHandoverActs();
});

async function onHandoverActAdd() {
  await axios.post('/api/handover-acts/', handoverActToAdd.value);
  handoverActToAdd.value = {
    request: '',
    receiver_user: 1,
    issuer_user: 1,
    inventory_tag: '',
    workplace_location: ''
  };
  await fetchHandoverActs();
}

async function onRemoveClick(act) {
  await axios.delete(`/api/handover-acts/${act.id}/`);
  await fetchHandoverActs();
}

function onEditClick(act) {
  handoverActToEdit.value = { ...act };
}

async function onUpdateHandoverAct() {
  const payload = { ...handoverActToEdit.value };
  const id = payload.id;
  delete payload.id;

  await axios.put(`/api/handover-acts/${id}/`, payload);
  await fetchHandoverActs();
}

async function fetchUserInfo() {
  const r = await axios.get('/api/user-info/');
  userInfo.value = r.data;
}

async function exportToExcel() {
  const r = await axios.get('/api/handover-acts/export/', {
    params: buildFilterParams(),
    responseType: 'blob'
  });

  const url = window.URL.createObjectURL(new Blob([r.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', 'handover-acts.xlsx');
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}
</script>

<template>
  <div class="container py-4">
    <h4 class="mb-3">Оформить акт выдачи оборудования</h4>
    <form @submit.prevent.stop="onHandoverActAdd">
      <div class="row g-3">
        <div class="col-md-4">
          <div class="form-floating">
            <select class="form-select" id="actReqSelect" v-model="handoverActToAdd.request" required>
              <option :value="req.id" v-for="req in buildRequests" :key="req.id">
                Заявка #{{ req.id }} ({{ req.target_workload }})
              </option>
            </select>
            <label for="actReqSelect">Заявка на выдачу</label>
          </div>
        </div>

        <div class="col-md-4">
          <div class="form-floating">
            <input type="text" class="form-control" id="tagInput" v-model="handoverActToAdd.inventory_tag" required />
            <label for="tagInput">Инвентарный номер</label>
          </div>
        </div>

        <div class="col-md-4">
          <div class="form-floating">
            <input type="text" class="form-control" id="locationInput" v-model="handoverActToAdd.workplace_location" required />
            <label for="locationInput">Место установки (кабинет)</label>
          </div>
        </div>

        <div class="col-md-6">
          <div class="form-floating">
            <input type="number" class="form-control" id="receiverInput" v-model="handoverActToAdd.receiver_user" min="1" required />
            <label for="receiverInput">ID получателя</label>
          </div>
        </div>

        <div class="col-md-6">
          <div class="form-floating">
            <input type="number" class="form-control" id="issuerInput" v-model="handoverActToAdd.issuer_user" min="1" required />
            <label for="issuerInput">ID инженера</label>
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
          <th>Инв. номер</th>
          <th>Кабинет</th>
          <th>Заявка</th>
          <th>Получатель</th>
          <th>Выдал</th>
          <th v-if="userInfo.is_superuser">Пользователь</th>
        </tr>
        <tr>
          <th style="width: 80px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID" v-model="filters.id" @input="onFilterInput" />
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Инв. №..." v-model="filters.inventory_tag" @input="onFilterInput" />
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Кабинет..." v-model="filters.workplace_location" @input="onFilterInput" />
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.request" @change="fetchHandoverActs">
              <option value="">Все заявки</option>
              <option v-for="req in buildRequests" :key="req.id" :value="req.id">
                Заявка #{{ req.id }} ({{ req.target_workload }})
              </option>
            </select>
          </th>
          <th style="width: 110px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID получ." v-model="filters.receiver_user" @input="onFilterInput" />
          </th>
          <th style="width: 110px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID инж." v-model="filters.issuer_user" @input="onFilterInput" />
          </th>
          <th v-if="userInfo.is_superuser">
            <select class="form-select form-select-sm" v-model="selectedUserId" @change="fetchHandoverActs">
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
        <tr v-else v-for="item in handoverActs" :key="item.id">
          <td>{{ item.id }}</td>
          <td><code>{{ item.inventory_tag }}</code></td>
          <td>{{ item.workplace_location }}</td>
          <td>Заявка #{{ item.request }} ({{ requestsById[item.request] ?? item.request }})</td>
          <td>Пользователь {{ item.receiver_user }}</td>
          <td>Инженер {{ item.issuer_user }}</td>
          <td v-if="userInfo.is_superuser">{{ usersById[item.user] ?? item.user ?? '—' }}</td>
        </tr>
      </tbody>
    </table>

    <h4 class="my-4">Управление актами</h4>
    <div
      v-for="item in handoverActs"
      :key="item.id"
      class="d-flex align-items-center justify-content-between border p-2 mb-2 rounded bg-light"
    >
      <div>
        <strong>{{ item.inventory_tag }}</strong>
      </div>

      <div class="d-flex gap-2">
        <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#editHandoverActModal" @click="onEditClick(item)">
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>

    <div class="modal fade" id="editHandoverActModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактировать акт выдачи</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row g-3">
              <div class="col-12">
                <div class="form-floating">
                  <select class="form-select" id="editActReqSelect" v-model="handoverActToEdit.request" required>
                    <option :value="req.id" v-for="req in buildRequests" :key="req.id">
                      Заявка #{{ req.id }} ({{ req.target_workload }})
                    </option>
                  </select>
                  <label for="editActReqSelect">Заявка на выдачу</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <input type="text" class="form-control" id="editTagInput" v-model="handoverActToEdit.inventory_tag" required />
                  <label for="editTagInput">Инвентарный номер</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <input type="text" class="form-control" id="editLocationInput" v-model="handoverActToEdit.workplace_location" required />
                  <label for="editLocationInput">Место установки (кабинет)</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <input type="number" class="form-control" id="editReceiverInput" v-model="handoverActToEdit.receiver_user" min="1" required />
                  <label for="editReceiverInput">ID получателя</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-floating">
                  <input type="number" class="form-control" id="editIssuerInput" v-model="handoverActToEdit.issuer_user" min="1" required />
                  <label for="editIssuerInput">ID инженера</label>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateHandoverAct">Сохранить</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>