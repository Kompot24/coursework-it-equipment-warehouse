<script setup>
import { computed, onBeforeMount, ref } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
import { Modal } from 'bootstrap';

const categories = ref([]);
const categoryToAdd = ref({
  name: '',
  is_standalone: false
});

const categoryToEdit = ref({});
const loading = ref(false);

const categoryPictureRef = ref(null);
const categoryAddPictureUrl = ref('');
const categoryEditPictureRef = ref(null);
const previewPictureUrl = ref('');

const filters = ref({
  id: '',
  name: '',
  is_standalone: '',
  has_picture: ''
});

let filterTimer = null;
function onFilterInput() {
  clearTimeout(filterTimer);
  filterTimer = setTimeout(() => {
    fetchCategories();
  }, 300);
}

function resetFilters() {
  filters.value = {
    id: '',
    name: '',
    is_standalone: '',
    has_picture: ''
  };
  fetchCategories();
}

const exportUrl = computed(() => {
  const params = new URLSearchParams(filters.value);
  return `/api/categories/export/?${params.toString()}`;
});

const stats = ref({
  count: 0,
  avg: 0,
  max: 0,
  min: 0
});

async function fetchStats() {
  const r = await axios.get('/api/categories/stats/', { params: filters.value });
  stats.value = r.data;
}

async function fetchCategories() {
  loading.value = true;
  const r = await axios.get('/api/categories/', { params: filters.value });
  categories.value = r.data;
  await fetchStats();
  loading.value = false;
}

onBeforeMount(async () => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
  await fetchCategories();
});

async function onCategoryAdd() {
  const formData = new FormData();
  formData.append('name', categoryToAdd.value.name);
  formData.append('is_standalone', categoryToAdd.value.is_standalone);
  if (categoryPictureRef.value?.files?.[0]) {
    formData.append('picture', categoryPictureRef.value.files[0]);
  }

  await axios.post('/api/categories/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });

  categoryToAdd.value = {
    name: '',
    is_standalone: false
  };
  if (categoryPictureRef.value) {
    categoryPictureRef.value.value = '';
  }
  categoryAddPictureUrl.value = '';

  await fetchCategories();
}

async function onRemoveClick(category) {
  await axios.delete(`/api/categories/${category.id}/`);
  await fetchCategories();
}

function onEditClick(category) {
  categoryToEdit.value = { ...category };
}

async function onUpdateCategory() {
  const formData = new FormData();
  formData.append('name', categoryToEdit.value.name);
  formData.append('is_standalone', categoryToEdit.value.is_standalone);
  if (categoryEditPictureRef.value?.files?.[0]) {
    formData.append('picture', categoryEditPictureRef.value.files[0]);
  }

  await axios.patch(`/api/categories/${categoryToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });

  if (categoryEditPictureRef.value) {
    categoryEditPictureRef.value.value = '';
  }

  await fetchCategories();
}

function categoryAddPictureChange() {
  const file = categoryPictureRef.value?.files?.[0];
  categoryAddPictureUrl.value = file ? URL.createObjectURL(file) : '';
}

function onPictureClick(url) {
  const fullUrl = url.startsWith('http') ? url : `http://localhost:8000${url}`;
  previewPictureUrl.value = fullUrl;
  const modalEl = document.getElementById('picturePreviewModal');
  Modal.getOrCreateInstance(modalEl).show();
}
</script>

<template>
  <div class="container py-4">
    <h4 class="mb-3">Добавить категорию</h4>
    <form @submit.prevent.stop="onCategoryAdd">
      <div class="row g-3">
        <div class="col-md-6">
          <div class="form-floating">
            <input type="text" class="form-control" id="categoryNameInput" v-model="categoryToAdd.name" required />
            <label for="categoryNameInput">Название категории</label>
          </div>
        </div>

        <div class="col-md-4 d-flex align-items-center">
          <div class="form-check">
            <input class="form-check-input" type="checkbox" id="checkStandaloneAdd" v-model="categoryToAdd.is_standalone" />
            <label class="form-check-label" for="checkStandaloneAdd">Самостоятельное устройство</label>
          </div>
        </div>

        <div class="col-auto">
          <input class="form-control" type="file" accept="image/*" ref="categoryPictureRef" @change="categoryAddPictureChange" />
        </div>

        <div class="col-auto" v-if="categoryAddPictureUrl">
          <img :src="categoryAddPictureUrl" style="max-height: 60px;" class="rounded border" alt="Превью" />
        </div>

        <div class="col-12">
          <button class="btn btn-primary" type="submit">Добавить</button>
        </div>
      </div>
    </form>

    <div class="d-flex justify-content-between align-items-center my-4">
      <h4 class="mb-0">Категории на складе</h4>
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
          <th>Название</th>
          <th>Тип</th>
          <th>Изображение</th>
        </tr>
        <tr>
          <th style="width: 80px;">
            <input type="number" class="form-control form-control-sm" placeholder="ID" v-model="filters.id" @input="onFilterInput" />
          </th>
          <th>
            <input type="text" class="form-control form-control-sm" placeholder="Название..." v-model="filters.name" @input="onFilterInput" />
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.is_standalone" @change="fetchCategories">
              <option value="">Все</option>
              <option value="true">Самостоятельное устройство</option>
              <option value="false">Комплектующее</option>
            </select>
          </th>
          <th>
            <select class="form-select form-select-sm" v-model="filters.has_picture" @change="fetchCategories">
              <option value="">Все</option>
              <option value="true">С фото</option>
              <option value="false">Без фото</option>
            </select>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading">
          <td colspan="4" class="text-center text-muted">Загрузка данных...</td>
        </tr>
        <tr v-else v-for="item in categories" :key="item.id">
          <td>{{ item.id }}</td>
          <td><strong>{{ item.name }}</strong></td>
          <td>{{ item.is_standalone ? 'Самостоятельное устройство' : 'Комплектующее' }}</td>
          <td v-if="item.picture">
            <img :src="item.picture" style="max-height: 60px; cursor: pointer;" class="rounded border shadow-sm" @click="onPictureClick(item.picture)" />
          </td>
          <td v-else class="text-muted">Нет фото</td>
        </tr>
      </tbody>
    </table>

    <h4 class="my-4">Управление категориями</h4>
    <div
      v-for="item in categories"
      :key="item.id"
      class="d-flex align-items-center justify-content-between border p-2 mb-2 rounded bg-light"
    >
      <div>
        <strong>{{ item.name }}</strong>
        <span class="text-muted ms-2">({{ item.is_standalone ? 'Самостоятельное устройство' : 'Комплектующее' }})</span>
      </div>

      <div class="d-flex gap-2">
        <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#editCategoryModal" @click="onEditClick(item)">
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>

    <div class="modal fade" id="editCategoryModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h1 class="modal-title fs-5">Редактировать категорию</h1>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row g-3">
              <div class="col-12">
                <div class="form-floating">
                  <input type="text" class="form-control" id="editCategoryName" v-model="categoryToEdit.name" required />
                  <label for="editCategoryName">Название категории</label>
                </div>
              </div>
              <div class="col-12">
                <div class="form-check">
                  <input class="form-check-input" type="checkbox" id="editStandaloneCheck" v-model="categoryToEdit.is_standalone" />
                  <label class="form-check-label" for="editStandaloneCheck">Самостоятельное устройство</label>
                </div>
              </div>
              <div class="col-12">
                <label class="form-label">Заменить изображение</label>
                <input class="form-control" type="file" accept="image/*" ref="categoryEditPictureRef" />
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
            <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateCategory">Сохранить</button>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="picturePreviewModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content">
          <div class="modal-header border-0 pb-0">
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body text-center pt-0">
            <img :src="previewPictureUrl" class="img-fluid rounded shadow" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
</style>