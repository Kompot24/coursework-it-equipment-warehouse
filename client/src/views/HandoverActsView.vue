<script setup>
import { computed, onBeforeMount, ref, watch } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
import { storeToRefs } from 'pinia';
import { useUserStore } from '@/stores/userStore';

const userStore = useUserStore();
const { isSuperuser, users } = storeToRefs(userStore);

const handoverActs = ref([]);
const buildRequests = ref([]);
const loading = ref(false);

const handoverActToAdd = ref({
  request: '',
  receiver_user: 1,
  issuer_user: 1,
  inventory_tag: '',
  workplace_location: ''
});
const handoverActToEdit = ref({});

const filters = ref({
  id: '',
  inventory_tag: '',
  workplace_location: '',
  request: '',
  receiver_user: '',
  issuer_user: '',
  user: ''
});

const page = ref(0);
const pageItemsCount = ref(15);

const paginatedActs = computed(() =>
  handoverActs.value.slice(
    page.value * pageItemsCount.value,
    (page.value + 1) * pageItemsCount.value
  )
);

const pagesCount = computed(() =>
  Math.ceil(handoverActs.value.length / pageItemsCount.value)
);

const exportUrl = computed(() => {
  const params = new URLSearchParams(filters.value);
  return `/api/handover-acts/export/?${params.toString()}`;
});

const stats = ref({
  count: 0,
  avg: 0,
  max: 0,
  min: 0
});

async function fetchStats() {
  const r = await axios.get('/api/handover-acts/stats/', {
    params: { ...filters.value }
  });
  stats.value = r.data;
}

async function fetchHandoverActs() {
  loading.value = true;
  const r = await axios.get('/api/handover-acts/', {
    params: { ...filters.value }
  });
  handoverActs.value = r.data;
  await fetchStats();
  loading.value = false;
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
      fetchHandoverActs();
    }, 250);
  },
  { deep: true }
);

function resetFilters() {
  filters.value = {
    id: '',
    inventory_tag: '',
    workplace_location: '',
    request: '',
    receiver_user: '',
    issuer_user: '',
    user: ''
  };
}

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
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
  const payload = {
    request: handoverActToEdit.value.request,
    receiver_user: handoverActToEdit.value.receiver_user,
    issuer_user: handoverActToEdit.value.issuer_user,
    inventory_tag: handoverActToEdit.value.inventory_tag,
    workplace_location: handoverActToEdit.value.workplace_location
  };

  await axios.patch(`/api/handover-acts/${handoverActToEdit.value.id}/`, payload);
  await fetchHandoverActs();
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
      <h4 class="mb-0">Акты выдачи оборудования</h4>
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
          <th>Инв. номер</th>
          <th>Кабинет</th>
          <th>Заявка</th>
          <th>Получатель</th>
          <th>Выдал</th>
          <th v-if="isSuperuser">Пользователь</th>
          <th>Действия</th>
        </tr>
        <tr>
          <th style="width: 80px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID" v-model="filters.id" />
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Инв. №..." v-model="filters.inventory_tag" />
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Кабинет..." v-model="filters.workplace_location" />
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.request">
              <option value="">Все заявки</option>
              <option v-for="req in buildRequests" :key="req.id" :value="req.id">
                Заявка #{{ req.id }} ({{ req.target_workload }})
              </option>
            </select>
          </th>
          <th style="width: 110px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID получ." v-model="filters.receiver_user" />
          </th>
          <th style="width: 110px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID инж." v-model="filters.issuer_user" />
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
        <tr v-else v-for="item in paginatedActs" :key="item.id">
          <td>{{ item.id }}</td>
          <td><code>{{ item.inventory_tag }}</code></td>
          <td>{{ item.workplace_location }}</td>
          <td>Заявка #{{ item.request }} ({{ item.request_instance?.target_workload ?? item.request }})</td>
          <td>Пользователь {{ item.receiver_user }}</td>
          <td>Инженер {{ item.issuer_user }}</td>
          <td v-if="isSuperuser">{{ item.user_instance?.username ?? '—' }}</td>
          <td class="text-nowrap">
            <button
              class="btn btn-sm btn-success me-1"
              data-bs-toggle="modal"
              data-bs-target="#editHandoverActModal"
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