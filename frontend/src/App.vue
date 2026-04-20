<template>
  <div id="app">
    <NavBar />
    <main class="container">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import NavBar from "./components/NavBar.vue";
</script>

<style>
.container { max-width: 768px; margin: 0 auto; padding: 1rem; }
</style>
