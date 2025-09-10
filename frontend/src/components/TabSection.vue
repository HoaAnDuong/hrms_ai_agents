<template>
  <div id="iliejls-2" class="right-column gjs-grid-column">
    <router-link :to="{ name: 'main' }" title="Chat truyền thống" id="inycnk6-2" class="tab-button" :class="{ active: active_index === 0 }">
      <i id="iydsa3c-2" class="fas fa-comments fa-xl"></i>
    </router-link>
    <router-link :to="{ name: 'employee-list' }" title="Quản lý nhân sự" id="ikb0d8z-2" class="tab-button" :class="{ active: active_index === 1 }">
      <i id="irtw7o8-2" class="fas fa-xl fa-users"></i>
    </router-link>
    <router-link :to="{ name: 'department-list' }" title="Quản lý phòng ban" id="ikcv8fh-2" class="tab-button" :class="{ active: active_index === 2 }">
      <i id="i7aamjy-2" class="fas fa-xl fa-sitemap"></i>
    </router-link>
    <router-link :to="{ name: 'position-list' }" title="Quản lý các vị trí trong công ty" id="idxmgb4-2" class="tab-button" :class="{ active: active_index === 3 }">
      <i id="iifg7zk-2" class="fas fa-briefcase fa-xl"></i>
    </router-link>
    <!-- <router-link :to="{ name: 'appointment-letter-list' }" title="Quản lý nghỉ phép" id="imk0lan-2" class="tab-button" :class="{ active: active_index === 4 }">
      <i id="iuvc8jf-2" class="fas fa-calendar-alt fa-xl"></i>
    </router-link>
    <router-link :to="{ name: 'resignation-list' }" title="Quản lý nghỉ việc" id="i05i336-2" class="tab-button" :class="{ active: active_index === 5 }">
      <i id="ibvvx9a-2" class="fas fa-door-open fa-xl"></i>
    </router-link> -->
    <router-link :to="{ name: 'performance-list' }" title="Quản lý hiệu suất" id="i7x1yvk-2" class="tab-button" :class="{ active: active_index === 6 }">
      <i id="iicfdab-2" class="fas fa-chart-line fa-xl"></i>
    </router-link>
    <router-link :to="{ name: 'job-opening-list' }" title="Đăng bài tuyển dụng" id="itu32rg-2" class="tab-button" :class="{ active: active_index === 7 }">
      <i id="i94hurh-2" class="fas fa-xl fa-users-viewfinder"></i>
    </router-link>
    <router-link :to="{ name: 'job-applicant-list' }" title="Danh sách CV" id="izmtx1g-2" class="tab-button" :class="{ active: active_index === 8 }">
      <i id="iw8iulr-2" class="fas fa-file-alt fa-xl"></i>
    </router-link>
    <router-link :to="{ name: 'interview-list' }" title="Phỏng vấn" id="id3wfeu-2" class="tab-button" :class="{ active: active_index === 9 }">
      <i id="i9dmjkk-2" class="fas fa-xl fa-clipboard"></i>
    </router-link>
    <router-link :to="{ name: 'chain-of-action-view' }" title="Quản lý luồng n8n" id="iitansm-2" class="tab-button" :class="{ active: active_index === 10 }">
      <i id="iczkn9c-2" class="fas fa-project-diagram fa-xl"></i>
    </router-link>
    <router-link :to="{ name: 'router-view' }" title="Cài đặt" id="ijvo3f5-2" class="tab-button" :class="{ active: active_index === 11 }">
      <i id="it88xxv-2" class="fas fa-cog fa-xl"></i>
    </router-link>
  </div>
</template>

<script setup>
import { defineProps } from 'vue';

const props = defineProps({
  active_index: {
    type: Number,
    default: 0,
  },
});
</script>
