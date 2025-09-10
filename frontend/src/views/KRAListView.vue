<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>Performance Management</h1>
        <h2 id="ikdkpn">KRA List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search KRAs..." class="shadow-border" v-model="searchTerm" @input="debouncedExecute"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" @click="goToKRAForm"><i class="fa-solid fa-plus"></i> Add KRA</button>
          </div>
        </div>
        <!-- KRA Overview Dashboard -->
        <div v-if="!isFetching && kras.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> KRA Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalKRAsChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetching" class="form-section shadow-border">
          <p style="text-align: center;">Loading KRA overview...</p>
        </div>
        <div v-else-if="error" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading KRA overview: {{ error.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Title</th>
              <th>Description</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetching">
              <tr>
                <td colspan="3" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="error">
              <tr>
                <td colspan="3" style="text-align: center; color: red;">Error loading KRAs: {{ error.message }}</td>
              </tr>
            </template>
            <template v-else-if="!kras || kras.length === 0">
              <tr>
                <td colspan="3" style="text-align: center;">No KRAs found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="kra in kras" :key="kra.name">
                <td>
                  <router-link :to="{ name: 'kra-details', params: { name: kra.name } }">{{ kra.title || kra.name }}</router-link>
                </td>
                <td>{{ kra.description }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'kra-details', params: { name: kra.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                  <a href="#" title="Delete" class="delete"><i class="fa-solid fa-trash"></i></a>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <router-link to="/appraisal-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Appraisals</button>
        </router-link>
        <router-link to="/appraisal-cycle-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Appraisal Cycles</button>
        </router-link>
        <router-link to="/goal-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Goals</button>
        </router-link>
        <router-link to="/kra-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">KRAs</button>
        </router-link>
        <router-link to="/appraisal-template-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Appraisal Templates</button>
        </router-link>
        <router-link to="/employee-performance-feedback-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Employee Feedback</button>
        </router-link>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="2" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import { useRouter } from 'vue-router';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const router = useRouter();
const kras = ref([]);
const searchTerm = ref('');
const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/KRA?fields=["name","title","description"]&limit_page_length=100';
    if (searchTerm.value) {
      url += `&filters=[["title", "like", "%${searchTerm.value}%"]]`;
    }
    return url;
  }),
  {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
    immediate: false,
  }
);

const totalKRAs = computed(() => kras.value.length);

const getGaugeChartOptions = (title, value, max = 100) => {
  return {
    title: {
      text: title,
      left: 'center',
      top: 'center',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    series: [
      {
        type: 'gauge',
        startAngle: 90,
        endAngle: -270,
        pointer: {
          show: false
        },
        progress: {
          show: true,
          overlap: false,
          roundCap: true,
          clip: false,
          itemStyle: {
            borderWidth: 1,
            borderColor: '#4682B4'
          }
        },
        axisLine: {
          lineStyle: {
            width: 10
          }
        },
        splitLine: {
          show: false
        },
        axisTick: {
          show: false
        },
        axisLabel: {
          show: false
        },
        data: [
          {
            value: value,
            name: title,
            title: {
              offsetCenter: ['0%', '-20%']
            },
            detail: {
              offsetCenter: ['0%', '0%']
            }
          }
        ],
        detail: {
          fontSize: 30,
          fontWeight: 'bolder',
          formatter: '{value}',
          color: 'inherit'
        },
        max: max
      }
    ]
  };
};

const totalKRAsChartOptions = computed(() => {
  return getGaugeChartOptions('Total KRAs', totalKRAs.value, Math.max(totalKRAs.value, 10));
});

const goToKRAForm = () => {
  router.push({ name: 'kra-form' });
};


const debounce = (func, delay) => {
  let timeout;
  return function(...args) {
    const context = this;
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(context, args), delay);
  };
};

const debouncedExecute = debounce(execute, 300); // Debounce by 300ms

onMounted(() => {
  debouncedExecute();
});

watch(data, (newData) => {
  if (newData && Array.isArray(newData)) {
    kras.value = newData;
  } else {
    kras.value = [];
  }
}, { immediate: true });

watch(searchTerm, () => {
  debouncedExecute();
});

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in KRAListView:", newError);
  }
});
</script>

<style scoped>

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.dashboard-item {
  width: 100%;
  box-sizing: border-box;
  position: relative;
  padding-bottom: 56.25%; /* 16:9 Aspect Ratio */
  height: auto;
  overflow: hidden;
  background-color: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 8px;
}

.dashboard-item .echarts-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}
</style>