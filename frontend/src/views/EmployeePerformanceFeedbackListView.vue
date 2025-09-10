<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>Performance Management</h1>
        <h2 id="ikdkpn">Employee Performance Feedback List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Feedbacks..." class="shadow-border" v-model="searchTerm" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" @click="goToEmployeePerformanceFeedbackForm"><i class="fa-solid fa-plus"></i> Add Feedback</button>
          </div>
        </div>
        <!-- Employee Performance Feedback Overview Dashboard -->
        <div v-if="!isFetching && feedbacks.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Employee Performance Feedback Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalFeedbacksChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="feedbacksByReviewerChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="feedbacksByEmployeeChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetching" class="form-section shadow-border">
          <p style="text-align: center;">Loading feedback overview...</p>
        </div>
        <div v-else-if="error" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading feedback overview: {{ error.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Employee Name</th>
              <th>Reviewer Name</th>
              <th>Appraisal Cycle</th>
              <th>Total Score</th>
              <th>Added On</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetching">
              <tr>
                <td colspan="6" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="error">
              <tr>
                <td colspan="6" style="text-align: center; color: red;">Error loading feedbacks: {{ error.message }}</td>
              </tr>
            </template>
            <template v-else-if="!feedbacks || feedbacks.length === 0">
              <tr>
                <td colspan="6" style="text-align: center;">No feedbacks found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="feedback in feedbacks" :key="feedback.name">
                <td>{{ feedback.employee_name }}</td>
                <td>{{ feedback.reviewer_name }}</td>
                <td>{{ feedback.appraisal_cycle }}</td>
                <td>{{ feedback.total_score }}</td>
                <td>{{ feedback.added_on }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'employee-performance-feedback-details', params: { name: feedback.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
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
import { useRouter, useRoute } from 'vue-router';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const router = useRouter();
const route = useRoute();

const feedbacks = ref([]);
const searchTerm = ref('');

const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/Employee Performance Feedback?fields=["name","employee_name","reviewer_name","appraisal_cycle","total_score","added_on"]&limit_page_length=100';
    if (searchTerm.value) {
      url += `&filters=[["employee_name", "like", "%${searchTerm.value}%"]]`;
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

const debounce = (func, delay) => {
  let timeout;
  return function(...args) {
    const context = this;
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(context, args), delay);
  };
};

const applyFiltersAndSearch = () => {
  execute();
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

const goToEmployeePerformanceFeedbackForm = () => {
  router.push({ name: 'employee-performance-feedback-form' });
};

const goToAppraisalList = () => {
  router.push({ name: 'appraisal-list' });
};

const goToAppraisalCycleList = () => {
  router.push({ name: 'appraisal-cycle-list' });
};

const goToGoalList = () => {
  router.push({ name: 'goal-list' });
};

const goToKRAList = () => {
  router.push({ name: 'kra-list' });
};

const goToAppraisalTemplateList = () => {
  router.push({ name: 'appraisal-template-list' });
};

const totalFeedbacks = computed(() => feedbacks.value.length);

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

const getPieChartOptions = (title, data, categoryColumn, valueColumn) => {
  return {
    title: {
      text: title,
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      top: 'center',
      data: data.map(item => item[categoryColumn])
    },
    series: [
      {
        name: title,
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['50%', '50%'],
        avoidLabelOverlap: false,
        label: {
          show: true,
          position: 'outer',
          formatter: '{b}: {d}%'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: true
        },
        data: data.map(item => ({
          name: item[categoryColumn],
          value: item[valueColumn]
        }))
      }
    ]
  };
};

const totalFeedbacksChartOptions = computed(() => {
  return getGaugeChartOptions('Total Feedbacks', totalFeedbacks.value, Math.max(totalFeedbacks.value, 10));
});

const feedbacksByReviewerChartData = computed(() => {
  const data = {};
  feedbacks.value.forEach(feedback => {
    const reviewerName = feedback.reviewer_name || 'Unknown';
    data[reviewerName] = (data[reviewerName] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const feedbacksByReviewerChartOptions = computed(() => {
  return getPieChartOptions(
    'Feedbacks by Reviewer',
    feedbacksByReviewerChartData.value,
    'name',
    'value'
  );
});

const feedbacksByEmployeeChartData = computed(() => {
  const data = {};
  feedbacks.value.forEach(feedback => {
    const employeeName = feedback.employee_name || 'Unknown';
    data[employeeName] = (data[employeeName] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const feedbacksByEmployeeChartOptions = computed(() => {
  return getPieChartOptions(
    'Feedbacks by Employee',
    feedbacksByEmployeeChartData.value,
    'name',
    'value'
  );
});


onMounted(() => {
  applyFiltersAndSearch();
});

watch(data, (newData) => {
  if (newData && Array.isArray(newData)) {
    feedbacks.value = newData;
  } else {
    feedbacks.value = [];
  }
}, { immediate: true });

watch(searchTerm, () => {
  debouncedApplyFiltersAndSearch();
});

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in EmployeePerformanceFeedbackListView:", newError);
  }
});
</script>

<style scoped>
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr); /* Force 2 columns */
  gap: 1rem; /* Equivalent to Tailwind's gap-4 */
}

.dashboard-item {
  /* Default for smaller screens */
  width: 100%;
  box-sizing: border-box; /* Include padding and border in the element's total width and height */
}

.full-width-chart {
  grid-column: span 2;
  height: 450px !important; /* Tăng chiều cao cho biểu đồ cột xếp chồng */
  padding-bottom: 0 !important; /* Ghi đè padding-bottom của pie chart */
}

.number-display-item {
  display: flex;
  flex-direction: column; /* Stack number and label vertically */
  justify-content: center;
  align-items: center;
  height: 250px; /* Ensure number display matches chart height */
  background-color: #ffffff; /* White background for prominence */
  border: 1px solid #ddd;
  border-radius: 12px; /* Slightly more rounded corners */
  padding: 1.5rem; /* Increased padding */
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15); /* Even stronger shadow */
}

.number-display {
  text-align: center;
}

.number-display .number {
  font-size: 6em; /* Even more significantly larger font size */
  font-weight: 900; /* Keep bolder font weight */
  color: #333; /* A strong, contrasting color */
  display: block;
  line-height: 1;
  text-shadow: 3px 3px 6px rgba(0, 0, 0, 0.25); /* Even stronger text shadow */
}

.number-display .label {
  font-size: 1.8em; /* Even more significantly larger font size */
  color: #555; /* Darker color for the label */
  display: block;
  margin-top: 0.8em; /* More space between number and label */
  text-shadow: 1.5px 1.5px 3px rgba(0, 0, 0, 0.15); /* Stronger text shadow */
}

/* General styling for dashboard items containing ECharts */
.dashboard-item .echarts-container {
  height: 450px; /* Default height for all charts */
  width: 100%;
}

/* For pie charts, enforce 16x9 aspect ratio */
.dashboard-item:not(.full-width-chart):not(.number-display-item) {
  position: relative;
  padding-bottom: 56.25%; /* 16:9 Aspect Ratio (9 / 16 * 100%) */
  height: auto; /* Allow height to be determined by content or explicit setting */
  overflow: hidden; /* Hide content that overflows the aspect ratio box */
  background-color: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 8px;
}

/* Ensure ECharts container fills the aspect ratio box for aspect ratio items */
.dashboard-item:not(.full-width-chart):not(.number-display-item) .echarts-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}

/* Responsive grid adjustments */
@media (min-width: 768px) {
  .dashboard-grid {
    grid-template-columns: repeat(2, 1fr); /* Two columns on medium and larger screens */
  }
}
@media (max-width: 767px) {
  .dashboard-grid {
    grid-template-columns: 1fr; /* Single column on small screens */
  }
}
</style>