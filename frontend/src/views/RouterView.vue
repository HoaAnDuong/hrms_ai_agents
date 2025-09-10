<template>
  <div class="main-container gjs-grid-row">
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="iytk87" class="middle-content">
        <h1>All Routes</h1>
        <div class="form-section shadow-border">
          <ul>
            <li v-for="route in routes" :key="route.name">
              <router-link :to="{ name: route.name }">{{ route.name }} ({{ route.path }})</router-link>
            </li>
          </ul>
        </div>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="1" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import TabSection from '../components/TabSection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const routes = ref([]);

onMounted(() => {
  routes.value = router.getRoutes().map(r => ({
    name: r.name,
    path: r.path
  })).filter(r => r.name); // Filter out routes without a name
});
</script>