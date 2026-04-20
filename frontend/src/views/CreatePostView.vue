<template>
  <div class="create-post">
    <h1>New Post</h1>
    <form @submit.prevent="handleSubmit">
      <input v-model="form.title" placeholder="Title" required />
      <textarea v-model="form.body" placeholder="Write your post..." rows="8" required></textarea>
      <label class="anon-toggle">
        <input type="checkbox" v-model="form.is_anonymous" />
        Post Anonymously
      </label>
      <button type="submit" :disabled="submitting">Publish</button>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import client from "../api/client";

const router = useRouter();
const form = reactive({ title: "", body: "", is_anonymous: false });
const submitting = ref(false);

async function handleSubmit() {
  submitting.value = true;
  try {
    const { data } = await client.post("/posts/", form);
    router.push(`/post/${data.id}`);
  } finally { submitting.value = false; }
}
</script>

<style scoped>
.create-post { max-width: 600px; margin: 1rem auto; }
form { display: flex; flex-direction: column; gap: 0.75rem; }
input, textarea { padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; }
.anon-toggle { display: flex; align-items: center; gap: 0.5rem; }
button { padding: 0.5rem; background: #333; color: #fff; border: none; border-radius: 4px; cursor: pointer; }
</style>
