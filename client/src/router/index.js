import { createRouter, createWebHistory } from 'vue-router'
import CategoriesView from '../views/CategoriesView.vue'
import ComponentsView from '../views/ComponentsView.vue'
import BuildRequestsView from '../views/BuildRequestsView.vue'
import AssemblyItemsView from '../views/AssemblyItemsView.vue'
import HandoverActsView from '../views/HandoverActsView.vue'
import LoginView from '@/views/LoginView.vue';
import { useUserStore } from '@/stores/userStore';

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/components'
    },
    {
      path: '/categories',
      name: 'categories',
      component: CategoriesView
    },
    {
      path: '/components',
      name: 'components',
      component: ComponentsView
    },
    {
      path: '/build-requests',
      name: 'build-requests',
      component: BuildRequestsView
    },
    {
      path: '/assembly-items',
      name: 'assembly-items',
      component: AssemblyItemsView
    },
    {
      path: '/handover-acts',
      name: 'handover-acts',
      component: HandoverActsView
    },
    { 
      path: '/login', 
      name: 'login', 
      component: LoginView 
    },
  ]
})

router.beforeEach(async (to) => {
  const userStore = useUserStore();
  if (!userStore.isLoaded) {
    await userStore.fetchUserInfo();
  }

  if (!userStore.isAuthenticated && to.path !== '/login') {
    return '/login';
  }

  if (userStore.isAuthenticated && to.path === '/login') {
    return '/';
  }
});

export default router