<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Job Requisition List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Job Requisitions..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <router-link :to="{ name: 'job-requisition-form' }" class="button primary"><i class="fa-solid fa-plus"></i> Add Job Requisition</router-link>
          </div>
        </div>
        <!-- Job Requisition Overview Dashboard -->
        <div v-if="!isFetchingJobRequisitions && !jobRequisitionsError && jobRequisitions.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Job Requisition Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalJobRequisitionsChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="jobRequisitionsByStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="jobRequisitionsByDepartmentChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="positionsByDesignationChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingJobRequisitions" class="form-section shadow-border">
          <p style="text-align: center;">Loading job requisition overview...</p>
        </div>
        <div v-else-if="jobRequisitionsError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading job requisition overview: {{ jobRequisitionsError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Naming Series</th>
              <th>Designation</th>
              <th>Department</th>
              <th>No. of Positions</th>
              <th>Status</th>
              <th>Posting Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetchingJobRequisitions">
              <tr>
                <td colspan="7" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="jobRequisitionsError">
              <tr>
                <td colspan="7" style="text-align: center; color: red;">Error loading job requisitions: {{ jobRequisitionsError.message }}</td>
              </tr>
            </template>
            <template v-else-if="!jobRequisitions || jobRequisitions.length === 0">
              <tr>
                <td colspan="7" style="text-align: center;">No job requisitions found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="req in jobRequisitions" :key="req.name">
                <td>
                  <router-link :to="{ name: 'job-requisition-details', params: { name: req.name } }">{{ req.naming_series }}</router-link>
                </td>
                <td>{{ req.designation }}</td>
                <td>{{ req.department }}</td>
                <td>{{ req.no_of_positions }}</td>
                <td>{{ req.status }}</td>
                <td>{{ req.posting_date }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'job-requisition-details', params: { name: req.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                  <a href="#" title="Delete" class="delete"><i class="fa-solid fa-trash"></i></a>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <router-link to="/job-opening-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Job Openings</button>
        </router-link>
        <router-link to="/job-applicant-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Job Applicants</button>
        </router-link>
        <router-link to="/interview-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Interviews</button>
        </router-link>
        <router-link to="/job-offer-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Job Offers</button>
        </router-link>
        <router-link to="/appointment-letter-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Appointment Letters</button>
        </router-link>
        <router-link to="/employee-referral-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Employee Referrals</button>
        </router-link>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="13" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const jobRequisitions = ref([]);
const searchQuery = ref('');
const { data: jobRequisitionsData, error: jobRequisitionsError, isFetching: isFetchingJobRequisitions, execute: fetchJobRequisitions } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/Job Requisition?fields=["name","naming_series","designation","department","no_of_positions","status","posting_date"]&limit_page_length=100';
    if (searchQuery.value) {
      url += `&filters=[["naming_series", "like", "%${searchQuery.value}%"]]`;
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

const totalJobRequisitionsChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Job Requisitions',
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
            value: jobRequisitions.value.length,
            name: 'Job Requisitions',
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

const jobRequisitionsByStatusChartOptions = computed(() => {
  const data = {};
  jobRequisitions.value.forEach(req => {
    const status = req.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return getPieChartOptions(
    'Job Requisitions by Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const jobRequisitionsByDepartmentChartOptions = computed(() => {
  const data = {};
  jobRequisitions.value.forEach(req => {
    const department = req.department || 'Unassigned';
    data[department] = (data[department] || 0) + 1;
  });
  return getPieChartOptions(
    'Job Requisitions by Department',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const positionsByDesignationChartOptions = computed(() => {
  const data = {};
  jobRequisitions.value.forEach(req => {
    const designation = req.designation || 'Unassigned';
    data[designation] = (data[designation] || 0) + (req.no_of_positions || 0);
  });

  const designations = Object.keys(data).sort();
  const positions = designations.map(designation => data[designation]);

  return {
    title: {
      text: 'Number of Positions by Designation',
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
      name: 'Number of Positions'
    },
    series: [
      {
        name: 'Positions',
        type: 'bar',
        data: positions,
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
  fetchJobRequisitions();
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

onMounted(() => {
  debouncedApplyFiltersAndSearch();
});

watch(searchQuery, () => {
  debouncedApplyFiltersAndSearch();
});

watch(jobRequisitionsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobRequisitions.value = newData;
    console.log("Job Requisition List data updated:", jobRequisitions.value);
  } else {
    jobRequisitions.value = [];
    console.log("Job Requisition List data is null or not an array.");
  }
}, { immediate: true });

watch(jobRequisitionsError, (newError) => {
  if (newError) {
    console.error("Error fetching data in JobRequisitionListView:", newError);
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