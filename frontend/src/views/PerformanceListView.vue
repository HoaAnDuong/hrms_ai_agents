<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh-3" class="middle-content">
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="filters gjs-grid-column">
            <label for="review-period-filter">Period:</label>
            <select type="text" id="review-period-filter" class="shadow-border" v-model="selectedReviewPeriod" @change="applyFiltersAndSearch">
              <option value="">All</option>
              <option v-for="period in reviewPeriods" :key="period" :value="period">{{ period }}</option>
            </select>
            <label for="status-filter">Status:</label>
            <select type="text" id="status-filter" class="shadow-border" v-model="selectedStatus" @change="applyFiltersAndSearch">
              <option value="">All</option>
              <option value="Not Started">Chưa bắt đầu</option>
              <option value="In Progress">Đang tiến hành</option>
              <option value="Pending Confirmation">Chờ xác nhận</option>
              <option value="Completed">Đã hoàn thành</option>
            </select>
            <label for="dept-filter">Department:</label>
            <select type="text" id="dept-filter" class="shadow-border" v-model="selectedDepartment" @change="applyFiltersAndSearch">
              <option value="">All</option>
              <option v-for="dept in departments" :key="dept.name" :value="dept.name">{{ dept.name }}</option>
            </select>
          </div>
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search by Employee or Period..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" class="primary" @click="goToPerformanceForm"><i class="fa-solid fa-plus"></i> Start New Review</button>
          </div>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Review Period</th>
              <th>Employee Name</th>
              <th>Position</th>
              <th>Department</th>
              <th>Review Status</th>
              <th>Review Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Q2 2025</td>
              <td>Nguyễn Văn A</td>
              <td>Software Engineer</td>
              <td>IT</td>
              <td><span class="status-badge status-in-progress">Đang tiến hành</span></td>
              <td>-</td>
              <td class="actions row-actions">
                <button type="button" title="View/Edit"><i class="fa-solid fa-edit"></i></button>
                <button type="button" title="Send Reminder"><i class="fa-solid fa-bell"></i></button>
              </td>
            </tr>
            <tr>
              <td>Q1 2025</td>
              <td>Trần Thị B</td>
              <td>Sales Executive</td>
              <td>Sales</td>
              <td><span class="status-badge status-completed">Đã hoàn thành</span></td>
              <td>2025-04-15</td>
              <td class="actions row-actions">
                <button type="button" title="View Details"><i class="fa-solid fa-eye"></i></button>
              </td>
            </tr>
            <tr>
              <td>Q2 2025</td>
              <td>Lê Văn C</td>
              <td>HR Specialist</td>
              <td>Human Resources</td>
              <td><span class="status-badge status-not-started">Chưa bắt đầu</span></td>
              <td>-</td>
              <td class="actions row-actions">
                <button type="button" title="Start Review"><i class="fa-solid fa-play"></i></button>
              </td>
            </tr>
            <tr>
              <td>Q1 2025</td>
              <td>Phạm Thị D</td>
              <td>Marketing Manager</td>
              <td>Sales</td>
              <td><span class="status-badge status-completed">Đã hoàn thành</span></td>
              <td>2025-04-10</td>
              <td class="actions row-actions">
                <button type="button" title="View Details"><i class="fa-solid fa-eye"></i></button>
              </td>
            </tr>
            <!-- Add more placeholder rows as needed -->
          </tbody>
        </table>
        <!-- Performance Overview Dashboard -->
        <div v-if="!isFetchingAllPerformances && !allPerformancesError && allPerformances.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Performance Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column number-display-item">
              <div class="number-display">
                <span class="number">{{ totalPerformanceReviews }}</span>
                <span class="label">Total Performance Reviews</span>
              </div>
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="performanceReviewsByStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="performanceReviewsByDepartmentChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="performanceReviewsByEmployeeChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="averageScoreDistributionChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingAllPerformances" class="form-section shadow-border">
          <p style="text-align: center;">Loading performance overview...</p>
        </div>
        <div v-else-if="allPerformancesError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading performance overview: {{ allPerformancesError.message }}</p>
        </div>
        <!-- Pagination (Optional) -->
        <!--
        <div class="pagination">
          <span class="disabled">&laquo;</span>
          <span class="current">1</span>
          <a href="#">&raquo;</a>
        </div>
        -->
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
        <router-link to="/performance-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Performance Reviews</button>
        </router-link>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="6" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const performances = ref([]);
const allPerformances = ref([]);
const departments = ref([]);
const reviewPeriods = ref([]);

const selectedReviewPeriod = ref('');
const selectedStatus = ref('');
const selectedDepartment = ref('');
const searchQuery = ref('');

const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Performance?fields=["name","review_period","employee_name","designation","department","status","review_date","total_score"]`;
    const filters = [];
    if (selectedReviewPeriod.value) {
      filters.push(`["review_period", "=", "${selectedReviewPeriod.value}"]`);
    }
    if (selectedStatus.value) {
      filters.push(`["status", "=", "${selectedStatus.value}"]`);
    }
    if (selectedDepartment.value) {
      filters.push(`["department", "=", "${selectedDepartment.value}"]`);
    }
    if (searchQuery.value) {
      filters.push(`["employee_name", "like", "%${searchQuery.value}%"]`);
    }
    if (filters.length > 0) {
      url += `&filters=[${filters.join(',')}]`;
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

const { data: allPerformancesData, error: allPerformancesError, isFetching: isFetchingAllPerformances, execute: fetchAllPerformances } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Performance?fields=["name","review_period","employee_name","department","status","total_score"]&limit_page_length=1000`;
    const filters = [];
    if (selectedReviewPeriod.value) {
      filters.push(`["review_period", "=", "${selectedReviewPeriod.value}"]`);
    }
    if (selectedStatus.value) {
      filters.push(`["status", "=", "${selectedStatus.value}"]`);
    }
    if (selectedDepartment.value) {
      filters.push(`["department", "=", "${selectedDepartment.value}"]`);
    }
    if (searchQuery.value) {
      filters.push(`["employee_name", "like", "%${searchQuery.value}%"]`);
    }
    if (filters.length > 0) {
      url += `&filters=[${filters.join(',')}]`;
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

const { data: departmentsData, execute: fetchDepartments } = useFrappeFetch('/api/resource/Department?fields=["name"]', { immediate: false });

const totalPerformanceReviews = computed(() => allPerformances.value.length);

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

const getBarChartOptions = (title, categories, data, yAxisName) => {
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
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    xAxis: {
      type: 'category',
      data: categories,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: yAxisName
    },
    series: [
      {
        name: title,
        type: 'bar',
        data: data,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
};

const totalPerformanceReviewsChartOptions = computed(() => {
  return getGaugeChartOptions('Total Reviews', totalPerformanceReviews.value, Math.max(totalPerformanceReviews.value, 10));
});

const performanceReviewsByStatusChartData = computed(() => {
  const data = {};
  allPerformances.value.forEach(review => {
    const status = review.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const performanceReviewsByStatusChartOptions = computed(() => {
  return getPieChartOptions(
    'Reviews by Status',
    performanceReviewsByStatusChartData.value,
    'name',
    'value'
  );
});

const performanceReviewsByDepartmentChartData = computed(() => {
  const data = {};
  allPerformances.value.forEach(review => {
    const department = review.department || 'Unassigned';
    data[department] = (data[department] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const performanceReviewsByDepartmentChartOptions = computed(() => {
  return getPieChartOptions(
    'Reviews by Department',
    performanceReviewsByDepartmentChartData.value,
    'name',
    'value'
  );
});

const performanceReviewsByEmployeeChartData = computed(() => {
  const data = {};
  allPerformances.value.forEach(review => {
    const employeeName = review.employee_name || 'Unknown';
    data[employeeName] = (data[employeeName] || 0) + 1;
  });
  const sortedEmployees = Object.keys(data).sort();
  const counts = sortedEmployees.map(employee => data[employee]);
  return { categories: sortedEmployees, data: counts };
});

const performanceReviewsByEmployeeChartOptions = computed(() => {
  const { categories, data } = performanceReviewsByEmployeeChartData.value;
  return getBarChartOptions(
    'Reviews by Employee',
    categories,
    data,
    'Number of Reviews'
  );
});

const averageScoreDistributionChartData = computed(() => {
  const scores = {};
  allPerformances.value.forEach(review => {
    const score = Math.round(review.total_score / 10) * 10; // Group scores by tens, e.g., 0-10, 11-20, etc.
    const category = `${score}-${score + 9}`;
    scores[category] = (scores[category] || 0) + 1;
  });

  const sortedCategories = Object.keys(scores).sort((a, b) => {
    const [aStart] = a.split('-').map(Number);
    const [bStart] = b.split('-').map(Number);
    return aStart - bStart;
  });
  const counts = sortedCategories.map(cat => scores[cat]);
  return { categories: sortedCategories, data: counts };
});

const averageScoreDistributionChartOptions = computed(() => {
  const { categories, data } = averageScoreDistributionChartData.value;
  return getBarChartOptions(
    'Average Score Distribution',
    categories,
    data,
    'Number of Reviews'
  );
});


const goToPerformanceForm = () => {
  router.push({ name: 'performance-form' });
};

const getStatusBadgeClass = (status) => {
  switch (status) {
    case 'Completed':
      return 'status-badge status-completed';
    case 'In Progress':
      return 'status-badge status-in-progress';
    case 'Pending Confirmation':
      return 'status-badge status-pending-confirm';
    case 'Not Started':
      return 'status-badge status-not-started';
    default:
      return 'status-badge';
  }
};

onMounted(() => {
  execute();
  fetchAllPerformances();
  fetchDepartments();
  // Populate review periods (example, could be fetched from API)
  reviewPeriods.value = ['Q1 2025', 'Q2 2025', 'Q3 2025', 'Q4 2025'];
});

watch(data, (newData) => {
  if (newData && Array.isArray(newData)) {
    performances.value = newData;
    console.log("Performance List data updated:", performances.value);
  } else {
    performances.value = [];
    console.log("Performance List data is null or not an array.");
  }
}, { immediate: true });

watch(allPerformancesData, (newData) => {
  if (newData && Array.isArray(newData)) {
    allPerformances.value = newData;
    console.log("All Performances data updated for charts:", allPerformances.value);
  } else {
    allPerformances.value = [];
    console.log("All Performances data for charts is null or not an array.");
  }
}, { immediate: true });

watch(departmentsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    departments.value = newData;
  }
});

const debounce = (func, delay) => {
  let timeout;
  return function(...args) {
    const context = this;
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(context, args), delay);
  };
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

watch([selectedReviewPeriod, selectedStatus, selectedDepartment, searchQuery], () => {
  debouncedApplyFiltersAndSearch();
});

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in PerformanceListView:", newError);
  }
});

watch(allPerformancesError, (newError) => {
  if (newError) {
    console.error("Error fetching all performances for charts:", newError);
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
  height: 250px; /* Fixed height for number display, can be adjusted */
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

/* For pie charts, enforce 16x9 aspect ratio */
.dashboard-item:nth-child(n+3) {
  position: relative;
  padding-bottom: 56.25%; /* 16:9 Aspect Ratio (9 / 16 * 100%) */
  height: auto; /* Allow height to be determined by content or explicit setting */
  overflow: hidden; /* Hide content that overflows the aspect ratio box */
  background-color: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 8px;
}

/* Ensure ECharts container fills the aspect ratio box */
.dashboard-item:nth-child(n+3) .echarts-container {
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