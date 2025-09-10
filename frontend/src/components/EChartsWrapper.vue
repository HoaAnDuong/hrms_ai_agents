<template>
  <div ref="chartContainer" class="echarts-container"></div>
</template>

<script setup>

import * as echarts from 'echarts';
import { ref, onMounted, onBeforeUnmount, watch } from 'vue';

const props = defineProps({
  options: {
    type: Object,
    required: true,
  },
});

const chartContainer = ref(null);
let chartInstance = null;
let resizeObserver = null;

onMounted(() => {
  if (chartContainer.value) {
    chartInstance = echarts.init(chartContainer.value);
    if (props.options) { // Add check for props.options
      chartInstance.setOption(props.options);
    }

    // Add resize observer
    resizeObserver = new ResizeObserver(() => {
      if (chartInstance) {
        chartInstance.resize();
      }
    });
    resizeObserver.observe(chartContainer.value);
  }
});

watch(() => props.options, (newOptions) => {
  if (chartInstance && newOptions) { // Add check for newOptions
    chartInstance.setOption(newOptions);
  }
}, { deep: true });

onBeforeUnmount(() => {
  if (chartInstance) {
    chartInstance.dispose();
    chartInstance = null;
  }
  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  }
});
</script>

<style scoped>
.echarts-container {
  width: 100%;
  height: 100%;
}
</style>