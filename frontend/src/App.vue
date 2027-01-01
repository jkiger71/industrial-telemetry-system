<template>
  <BApp>
    <div id="app">
      <Banner />
      <main class="main-content">
        <router-view />
      </main>
    </div>
  </BApp>
</template>

<script setup>
import Banner from './components/Banner.vue';
import { BApp } from 'bootstrap-vue-next'
</script>

<style>
/* Global styles only */
body {
  margin: 0;
  background-color: var(--bs-body-bg);
  color: var(--bs-body-color);
  transition: background-color 0.2s ease, color 0.2s ease;
}

.main-content {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 1.5rem;
}
</style>