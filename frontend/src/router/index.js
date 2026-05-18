import { createRouter, createWebHistory } from "vue-router";

import AnalysisPage from "../pages/AnalysisPage.vue";
import AnalyticsPage from "../pages/AnalyticsPage.vue";
import AuthPage from "../pages/AuthPage.vue";
import PhonesPage from "../pages/PhonesPage.vue";
import { useAuthStore } from "../stores/auth";

const routes = [
  {
    path: "/",
    redirect: "/analysis",
  },
  {
    path: "/auth",
    name: "auth",
    component: AuthPage,
    meta: { guestOnly: true },
  },
  {
    path: "/analysis",
    name: "analysis",
    component: AnalysisPage,
    meta: { requiresAuth: true },
  },
  {
    path: "/phones",
    name: "phones",
    component: PhonesPage,
    meta: { requiresAuth: true },
  },
  {
    path: "/analytics",
    name: "analytics",
    component: AnalyticsPage,
    meta: { requiresAuth: true },
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 };
  },
});

router.beforeEach(async (to) => {
  const authStore = useAuthStore();

  if (!authStore.initialized) {
    await authStore.bootstrap();
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: "auth" };
  }

  if (to.meta.guestOnly && authStore.isAuthenticated) {
    return { name: "analysis" };
  }

  return true;
});

export default router;
