<script setup>
import { computed, onBeforeMount, ref, watch } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
import { storeToRefs } from 'pinia';
import { useUserStore } from '@/stores/userStore';

const userStore = useUserStore();
const { isSuperuser, users } = storeToRefs(userStore);

const buildRequests = ref([]);
const loading = ref(false);

const buildRequestToAdd = ref({
  employee: 1,
  target_workload: '',
  request_type: 'assembly',
  status: 'pending',
  comment: ''
});
const buildRequestToEdit = ref({});

const filters = ref({
  id: '',
  target_workload: '',
  employee: '',
  request_type: '',
  status: '',
  comment: '',
  user: ''
});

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

const page = ref(0);
const pageItemsCount = ref(15);

const paginatedRequests = computed(() =>
  buildRequests.value.slice(
    page.value * pageItemsCount.value,
    (page.value + 1) * pageItemsCount.value
  )
);

const pagesCount = computed(() =>
  Math.ceil(buildRequests.value.length / pageItemsCount.value)
);

const exportUrl = computed(() => {
  const params = new URLSearchParams(filters.value);
  return `/api/build-requests/export/?${params.toString()}`;
});

const stats = ref({
  count: 0,
  avg: 0,
  max: 0,
  min: 0
});

async function fetchStats() {
  const r = await axios.get('/api/build-requests/stats/', {
    params: { ...filters.value }
  });
  stats.value = r.data;
}

async function fetchBuildRequests() {
  loading.value = true;
  const r = await axios.get('/api/build-requests/', {
    params: { ...filters.value }
  });
  buildRequests.value = r.data;
  await fetchStats();
  loading.value = false;
}

let filterTimer = null;
watch(
  filters,
  () => {
    page.value = 0;
    clearTimeout(filterTimer);
    filterTimer = setTimeout(() => {
      fetchBuildRequests();
    }, 250);
  },
  { deep: true }
);

function resetFilters() {
  filters.value = {
    id: '',
    target_workload: '',
    employee: '',
    request_type: '',
    status: '',
    comment: '',
    user: ''
  };
}

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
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
  const payload = {
    employee: buildRequestToEdit.value.employee,
    target_workload: buildRequestToEdit.value.target_workload,
    request_type: buildRequestToEdit.value.request_type,
    status: buildRequestToEdit.value.status,
    comment: buildRequestToEdit.value.comment || ''
  };

  await axios.patch(`/api/build-requests/${buildRequestToEdit.value.id}/`, payload);
  await fetchBuildRequests();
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
      <h4 class="mb-0">Заявки на сборку</h4>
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
          <th>Назначение</th>
          <th>ID сотрудника</th>
          <th>Тип</th>
          <th>Статус</th>
          <th>Комментарий</th>
          <th v-if="isSuperuser">Пользователь</th>
          <th>Действия</th>
        </tr>
        <tr>
          <th style="width: 80px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID" v-model="filters.id" />
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Назначение..." v-model="filters.target_workload" />
          </th>
          <th style="width: 110px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID сотр." v-model="filters.employee" />
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.request_type">
              <option value="">Все</option>
              <option value="assembly">Сборка</option>
              <option value="upgrade">Апгрейд</option>
            </select>
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.status">
              <option value="">Все</option>
              <option value="pending">Ожидает</option>
              <option value="in_progress">В сборке</option>
              <option value="completed">Готово</option>
              <option value="cancelled">Отменено</option>
            </select>
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Комментарий..." v-model="filters.comment" />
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
          <td :colspan="isSuperuser ? 8 : 7" class="text-center text-muted">Загрузка данных...</td>
        </tr>
        <tr v-else v-for="item in paginatedRequests" :key="item.id">
          <td>{{ item.id }}</td>
          <td><strong>{{ item.target_workload }}</strong></td>
          <td>{{ item.employee }}</td>
          <td>{{ typeLabels[item.request_type] ?? item.request_type }}</td>
          <td>{{ statusLabels[item.status] ?? item.status }}</td>
          <td>{{ item.comment }}</td>
          <td v-if="isSuperuser">{{ item.user_instance?.username ?? '—' }}</td>
          <td class="text-nowrap">
            <button
              class="btn btn-sm btn-success me-1"
              data-bs-toggle="modal"
              data-bs-target="#editBuildRequestModal"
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