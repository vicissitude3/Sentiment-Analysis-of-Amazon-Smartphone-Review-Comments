import { computed, ref } from "vue";
import { defineStore } from "pinia";

import { loginUser, registerUser, fetchCurrentUser } from "../api/auth";
import { setAccessToken } from "../api/client";

const ACCESS_TOKEN_KEY = "ecom_sentiment_access_token";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const accessToken = ref(localStorage.getItem(ACCESS_TOKEN_KEY) || "");
  const initialized = ref(false);
  const loading = ref(false);

  const isAuthenticated = computed(() => Boolean(accessToken.value && user.value));

  function persistToken(token) {
    accessToken.value = token;
    setAccessToken(token);
    if (token) {
      localStorage.setItem(ACCESS_TOKEN_KEY, token);
      return;
    }
    localStorage.removeItem(ACCESS_TOKEN_KEY);
  }

  async function bootstrap() {
    if (initialized.value) {
      return;
    }

    if (!accessToken.value) {
      initialized.value = true;
      return;
    }

    setAccessToken(accessToken.value);
    try {
      user.value = await fetchCurrentUser();
    } catch {
      persistToken("");
      user.value = null;
    } finally {
      initialized.value = true;
    }
  }

  async function login(payload) {
    loading.value = true;
    try {
      const response = await loginUser(payload);
      persistToken(response.access_token);
      user.value = response.user;
      initialized.value = true;
      return response;
    } finally {
      loading.value = false;
    }
  }

  async function register(payload) {
    loading.value = true;
    try {
      const response = await registerUser(payload);
      persistToken(response.access_token);
      user.value = response.user;
      initialized.value = true;
      return response;
    } finally {
      loading.value = false;
    }
  }

  function logout() {
    persistToken("");
    user.value = null;
    initialized.value = true;
  }

  setAccessToken(accessToken.value);

  return {
    user,
    accessToken,
    initialized,
    loading,
    isAuthenticated,
    bootstrap,
    login,
    register,
    logout,
  };
});
