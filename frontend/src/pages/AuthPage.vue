<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "../stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const mode = ref("login");
const errorMessage = ref("");

const loginForm = reactive({
  username: "",
  password: "",
});

const registerForm = reactive({
  username: "",
  password: "",
  confirm_password: "",
});

async function submitLogin() {
  errorMessage.value = "";
  try {
    await authStore.login(loginForm);
    router.push("/analysis");
  } catch (error) {
    errorMessage.value = error.message;
  }
}

async function submitRegister() {
  errorMessage.value = "";
  try {
    await authStore.register(registerForm);
    router.push("/analysis");
  } catch (error) {
    errorMessage.value = error.message;
  }
}
</script>

<template>
  <div class="auth-layout">
    <section class="auth-hero auth-stage" aria-hidden="true"></section>

    <section class="auth-panel panel auth-panel-card">
      <div class="auth-panel-head">
        <p class="eyebrow">ECom Sentiment</p>
        <h2>{{ mode === "login" ? "Sign in" : "Create account" }}</h2>
      </div>

      <div class="tab-strip auth-tab-strip">
        <button type="button" class="tab-button" :class="{ active: mode === 'login' }" @click="mode = 'login'">
          Sign In
        </button>
        <button type="button" class="tab-button" :class="{ active: mode === 'register' }" @click="mode = 'register'">
          Register
        </button>
      </div>

      <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

      <form v-if="mode === 'login'" class="form-stack" @submit.prevent="submitLogin">
        <label>
          Username
          <input v-model.trim="loginForm.username" type="text" required minlength="3" placeholder="Enter your username" />
        </label>
        <label>
          Password
          <input v-model="loginForm.password" type="password" required minlength="6" placeholder="Enter your password" />
        </label>
        <button class="primary-button" type="submit" :disabled="authStore.loading">
          {{ authStore.loading ? "Signing in..." : "Enter Workspace" }}
        </button>
      </form>

      <form v-else class="form-stack" @submit.prevent="submitRegister">
        <label>
          Username
          <input v-model.trim="registerForm.username" type="text" required minlength="3" placeholder="Choose a username" />
        </label>
        <label>
          Password
          <input v-model="registerForm.password" type="password" required minlength="6" placeholder="Create a password" />
        </label>
        <label>
          Confirm Password
          <input v-model="registerForm.confirm_password" type="password" required minlength="6" placeholder="Repeat the password" />
        </label>
        <button class="primary-button" type="submit" :disabled="authStore.loading">
          {{ authStore.loading ? "Creating account..." : "Create Account" }}
        </button>
      </form>
    </section>
  </div>
</template>
