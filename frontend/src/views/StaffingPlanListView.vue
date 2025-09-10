<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Staffing Plan List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Staffing Plans..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" @click="goToStaffingPlanForm"><i class="fa-solid fa-plus"></i> Add Staffing Plan</button>
          </div>
        </div>
        <!-- Staffing Plan Overview Dashboard -->
        <div v-if="!isFetchingStaffingPlans && !staffingPlansError && staffingPlans.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Staffing Plan Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalStaffingPlansChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="staffingPlansByCompanyChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="staffingPlansByDepartmentChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="totalVacanciesByDesignationChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingStaffingPlans" class="form-section shadow-border">
          <p style="text-align: center;">Loading staffing plan overview...</p>
        </div>
        <div v-else-if="staffingPlansError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading staffing plan overview: {{ staffingPlansError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Staffing Plan Name</th>
              <th>Company</th>
              <th>Department</th>
              <th>From Date</th>
              <th>To Date</th>
              <th>Total Estimated Budget</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetchingStaffingPlans">
              <tr>
                <td colspan="7" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="staffingPlansError">
              <tr>
                <td colspan="7" style="text-align: center; color: red;">Error loading staffing plans: {{ staffingPlansError.message }}</td>
              </tr>
            </template>
            <template v-else-if="!staffingPlans || staffingPlans.length === 0">
              <tr>
                <td colspan="7" style="text-align: center;">No staffing plans found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="plan in staffingPlans" :key="plan.name">
                <td>
                  <router-link :to="{ name: 'staffing-plan-details', params: { name: plan.name } }">{{ plan.name }}</router-link>
                </td>
                <td>{{ plan.company }}</td>
                <td>{{ plan.department }}</td>
                <td>{{ plan.from_date }}</td>
                <td>{{ plan.to_date }}</td>
                <td>{{ plan.total_estimated_budget }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'staffing-plan-details', params: { name: plan.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                  <a href="#" title="Delete" class="delete"><i class="fa-solid fa-trash"></i></a>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <router-link to="/employee-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">All Employees</button>
        </router-link>
        <router-link to="/staffing-plan-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Staffing Plans</button>
        </router-link>
        <router-link to="/job-requisition-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Job Requisitions</button>
        </router-link>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="12" />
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

const staffingPlans = ref([]);
const searchQuery = ref('');

const { data: staffingPlansData, error: staffingPlansError, isFetching: isFetchingStaffingPlans, execute: fetchStaffingPlans } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Staffing Plan?fields=["name","company","department","from_date","to_date","total_estimated_budget","staffing_plan_details"]&limit_page_length=100`;
    const filters = [];
    if (searchQuery.value) {
      filters.push(`["name", "like", "%${searchQuery.value}%"]`);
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

const totalStaffingPlansChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Staffing Plans',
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
            value: staffingPlans.value.length,
            name: 'Staffing Plans',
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
        }
      }
    ]
  };
});

const staffingPlansByCompanyChartOptions = computed(() => {
  const data = {};
  staffingPlans.value.forEach(plan => {
    const company = plan.company || 'Unassigned';
    data[company] = (data[company] || 0) + 1;
  });
  return getPieChartOptions(
    'Staffing Plans by Company',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const staffingPlansByDepartmentChartOptions = computed(() => {
  const data = {};
  staffingPlans.value.forEach(plan => {
    const department = plan.department || 'Unassigned';
    data[department] = (data[department] || 0) + 1;
  });
  return getPieChartOptions(
    'Staffing Plans by Department',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const totalVacanciesByDesignationChartOptions = computed(() => {
  const data = {};
  staffingPlans.value.forEach(plan => {
    if (plan.staffing_plan_details && Array.isArray(plan.staffing_plan_details)) {
      plan.staffing_plan_details.forEach(detail => {
        const designation = detail.designation || 'Unassigned';
        data[designation] = (data[designation] || 0) + (detail.vacancies || 0);
      });
    }
  });

  const designations = Object.keys(data).sort();
  const vacancies = designations.map(designation => data[designation]);

  return {
    title: {
      text: 'Total Vacancies by Designation',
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
      data: designations,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Vacancies'
    },
    series: [
      {
        name: 'Vacancies',
        type: 'bar',
        data: vacancies,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});


const debounce = (func, delay) => {
  let timeout;
  return function(...args) {
    const context = this;
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(context, args), delay);
  };
};

const applyFiltersAndSearch = () => {
  fetchStaffingPlans();
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

const goToStaffingPlanForm = () => {
  router.push({ name: 'staffing-plan-form' });
};

const goToEmployeeList = () => {
  router.push({ name: 'employee-list' });
};
const goToStaffingPlanList = () => {
  router.push({ name: 'staffing-plan-list' });
};
const goToJobRequisitionList = () => {
  router.push({ name: 'job-requisition-list' });
};

onMounted(() => {
  debouncedApplyFiltersAndSearch();
});

watch(searchQuery, () => {
  debouncedApplyFiltersAndSearch();
});

watch(staffingPlansData, (newData) => {
  if (newData && Array.isArray(newData)) {
    staffingPlans.value = newData;
    console.log("Staffing Plan List data updated:", staffingPlans.value);
  } else {
    staffingPlans.value = [];
    console.log("Staffing Plan List data is null or not an array.");
  }
}, { immediate: true });

watch(staffingPlansError, (newError) => {
  if (newError) {
    console.error("Error fetching data in StaffingPlanListView:", newError);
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