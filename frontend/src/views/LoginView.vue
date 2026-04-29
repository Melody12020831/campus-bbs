<template>
  <div class="login">
    <h1>Login</h1>
    <form @submit.prevent="handleLogin">
      <input v-model="form.username" placeholder="Student ID" required />
      <input v-model="form.password" type="password" placeholder="Password" required />
      <p v-if="error" class="error">{{ error }}</p>
      <button type="submit" :disabled="submitting">Login</button>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const router = useRouter();
const form = reactive({ username: "", password: "" });
const error = ref("");
const submitting = ref(false);

async function handleLogin() {
  error.value = "";
  submitting.value = true;
  try {
    await auth.login(form.username, form.password);
    router.push("/");
  } catch { error.value = "Invalid student ID or password."; }
  finally { submitting.value = false; }
}
</script>

<style scoped>
.login { max-width: 360px; margin: 2rem auto; }
form { display: flex; flex-direction: column; gap: 0.75rem; }
input { padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; }
button { padding: 0.5rem; background: #333; color: #fff; border: none; border-radius: 4px; cursor: pointer; }
button:disabled { opacity: 0.6; }
.error { color: red; margin: 0; }
</style>
