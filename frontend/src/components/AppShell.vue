<script setup>
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";

import { useAuthStore } from "../stores/auth";

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();

const navItems = [
  { name: "analysis", label: "Live Analysis", path: "/analysis" },
  { name: "phones", label: "Phone Explorer", path: "/phones" },
  { name: "analytics", label: "Brand Analytics", path: "/analytics" },
];

const activePath = computed(() => route.path);
const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

function signOut() {
  authStore.logout();
  router.push("/auth");
}
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand-mark">
        <p class="eyebrow">Amazon Mobile Review Lab</p>
        <h1>ECom Sentiment Studio</h1>
        <p class="muted">
          Explore review polarity, aspect cues, and brand-level summaries from one control desk.
        </p>
      </div>

      <nav class="nav-list">
        <RouterLink
          v-for="item in navItems"
          :key="item.name"
          :to="item.path"
          class="nav-link"
          :class="{ active: activePath.startsWith(item.path) }"
        >
          {{ item.label }}
        </RouterLink>
      </nav>

      <div class="sidebar-note">
        <span>Backend</span>
        <strong>{{ apiBaseUrl }}</strong>
      </div>
    </aside>

    <div class="workspace">
      <header class="topbar">
        <div>
          <p class="eyebrow">Authenticated Session</p>
          <h2>{{ authStore.user?.username || "Anonymous" }}</h2>
        </div>

        <div class="topbar-actions">
          <span class="inline-chip">
            {{ authStore.user?.is_admin ? "Admin" : "Research User" }}
          </span>
          <button class="ghost-button" type="button" @click="signOut">Sign Out</button>
        </div>
      </header>

      <main class="page-content">
        <slot />
      </main>
    </div>
  </div>
</template>
