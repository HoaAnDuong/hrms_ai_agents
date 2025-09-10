<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Job Opening List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Job Openings..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <router-link :to="{ name: 'job-opening-form' }" class="button primary"><i class="fa-solid fa-plus"></i> Add Job Opening</router-link>
          </div>
        </div>
        <!-- Job Opening Overview Dashboard -->
        <div v-if="!isFetchingJobOpenings && !jobOpeningsError && jobOpenings.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Job Opening Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalJobOpeningsChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="jobOpeningsByStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="jobOpeningsByDepartmentChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="vacanciesByDesignationChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingJobOpenings" class="form-section shadow-border">
          <p style="text-align: center;">Loading job opening overview...</p>
        </div>
        <div v-else-if="jobOpeningsError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading job opening overview: {{ jobOpeningsError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Job Title</th>
              <th>Designation</th>
              <th>Department</th>
              <th>Status</th>
              <th>Posted On</th>
              <th>Vacancies</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetchingJobOpenings">
              <tr>
                <td colspan="7" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="jobOpeningsError">
              <tr>
                <td colspan="7" style="text-align: center; color: red;">Error loading job openings: {{ jobOpeningsError.message }}</td>
              </tr>
            </template>
            <template v-else-if="!jobOpenings || jobOpenings.length === 0">
              <tr>
                <td colspan="7" style="text-align: center;">No job openings found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="job in jobOpenings" :key="job.name">
                <td>
                  <router-link :to="{ name: 'job-opening-details', params: { name: job.name } }">{{ job.name }}</router-link>
                </td>
                <td>{{ job.designation }}</td>
                <td>{{ job.department }}</td>
                <td>{{ job.status }}</td>
                <td>{{ job.posted_on }}</td>
                <td>{{ job.vacancies }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'job-opening-details', params: { name: job.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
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
    <TabSection :active_index="14" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const jobOpenings = ref([]);
const searchQuery = ref('');
const { data: jobOpeningsData, error: jobOpeningsError, isFetching: isFetchingJobOpenings, execute: fetchJobOpenings } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/Job Opening?fields=["name","job_title","designation","department","status","posted_on","vacancies"]&limit_page_length=100';
    if (searchQuery.value) {
      url += `&filters=[["job_title", "like", "%${searchQuery.value}%"]]`;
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

const totalJobOpeningsChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Job Openings',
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
            value: jobOpenings.value.length,
            name: 'Job Openings',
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

const jobOpeningsByStatusChartOptions = computed(() => {
  const data = {};
  jobOpenings.value.forEach(job => {
    const status = job.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return getPieChartOptions(
    'Job Openings by Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const jobOpeningsByDepartmentChartOptions = computed(() => {
  const data = {};
  jobOpenings.value.forEach(job => {
    const department = job.department || 'Unassigned';
    data[department] = (data[department] || 0) + 1;
  });
  return getPieChartOptions(
    'Job Openings by Department',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const vacanciesByDesignationChartOptions = computed(() => {
  const data = {};
  jobOpenings.value.forEach(job => {
    const designation = job.designation || 'Unassigned';
    data[designation] = (data[designation] || 0) + (job.vacancies || 0);
  });

  const designations = Object.keys(data).sort();
  const vacancies = designations.map(designation => data[designation]);

  return {
    title: {
      text: 'Vacancies by Designation',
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
  fetchJobOpenings();
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

onMounted(() => {
  debouncedApplyFiltersAndSearch();
});

watch(searchQuery, () => {
  debouncedApplyFiltersAndSearch();
});

watch(jobOpeningsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobOpenings.value = newData;
    console.log("Job Opening List data updated:", jobOpenings.value);
  } else {
    jobOpenings.value = [];
    console.log("Job Opening List data is null or not an array.");
  }
}, { immediate: true });

watch(jobOpeningsError, (newError) => {
  if (newError) {
    console.error("Error fetching data in JobOpeningListView:", newError);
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