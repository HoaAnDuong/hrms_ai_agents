<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Job Applicant List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Job Applicants..." class="shadow-border" v-model="searchQuery" @input="applyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <router-link :to="{ name: 'job-applicant-form' }" class="button primary"><i class="fa-solid fa-plus"></i> Add Job Applicant</router-link>
          </div>
        </div>
        <!-- Job Applicant Overview Dashboard -->
        <div v-if="!isFetchingJobApplicants && !jobApplicantsError && jobApplicants.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Job Applicant Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalJobApplicantsChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="jobApplicantsByStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="jobApplicantsByJobTitleChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="jobApplicantsBySourceChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="applicantRatingDistributionChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingJobApplicants" class="form-section shadow-border">
          <p style="text-align: center;">Loading job applicant overview...</p>
        </div>
        <div v-else-if="jobApplicantsError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading job applicant overview: {{ jobApplicantsError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Applicant Name</th>
              <th>Email ID</th>
              <th>Job Title</th>
              <th>Designation</th>
              <th>Status</th>
              <th>Applicant Rating</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetchingJobApplicants">
              <tr>
                <td colspan="7" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="jobApplicantsError">
              <tr>
                <td colspan="7" style="text-align: center; color: red;">Error loading job applicants: {{ jobApplicantsError.message }}</td>
              </tr>
            </template>
            <template v-else-if="!jobApplicants || jobApplicants.length === 0">
              <tr>
                <td colspan="7" style="text-align: center;">No job applicants found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="applicant in jobApplicants" :key="applicant.name">
                <td>
                  <router-link :to="{ name: 'job-applicant-details', params: { name: applicant.name } }">{{ applicant.applicant_name }}</router-link>
                </td>
                <td>{{ applicant.email_id }}</td>
                <td>{{ applicant.job_title }}</td>
                <td>{{ applicant.designation }}</td>
                <td>{{ applicant.status }}</td>
                <td>{{ applicant.applicant_rating }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'job-applicant-details', params: { name: applicant.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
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
    <TabSection :active_index="15" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const jobApplicants = ref([]);
const searchQuery = ref('');
const { data: jobApplicantsData, error: jobApplicantsError, isFetching: isFetchingJobApplicants, execute: fetchJobApplicants } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/Job Applicant?fields=["name","applicant_name","email_id","job_title","designation","status","applicant_rating","source"]&limit_page_length=100';
    if (searchQuery.value) {
      url += `&filters=[["applicant_name", "like", "%${searchQuery.value}%"]]`;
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

const totalJobApplicantsChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Job Applicants',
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
            value: jobApplicants.value.length,
            name: 'Job Applicants',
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

const jobApplicantsByStatusChartOptions = computed(() => {
  const data = {};
  jobApplicants.value.forEach(applicant => {
    const status = applicant.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return getPieChartOptions(
    'Job Applicants by Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const jobApplicantsByJobTitleChartOptions = computed(() => {
  const data = {};
  jobApplicants.value.forEach(applicant => {
    const jobTitle = applicant.job_title || 'Unassigned';
    data[jobTitle] = (data[jobTitle] || 0) + 1;
  });
  return getPieChartOptions(
    'Job Applicants by Job Title',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const jobApplicantsBySourceChartOptions = computed(() => {
  const data = {};
  jobApplicants.value.forEach(applicant => {
    const source = applicant.source || 'Unknown';
    data[source] = (data[source] || 0) + 1;
  });
  return getPieChartOptions(
    'Job Applicants by Source',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const applicantRatingDistributionChartOptions = computed(() => {
  const data = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 };
  jobApplicants.value.forEach(applicant => {
    const rating = applicant.applicant_rating;
    if (rating >= 1 && rating <= 5) {
      data[rating]++;
    }
  });

  const ratings = Object.keys(data).sort();
  const counts = ratings.map(rating => data[rating]);

  return {
    title: {
      text: 'Applicant Rating Distribution',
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
      data: ratings.map(r => `Rating ${r}`),
      axisLabel: {
        rotate: 0,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Applicants'
    },
    series: [
      {
        name: 'Applicants',
        type: 'bar',
        data: counts,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const applyFiltersAndSearch = () => {
  fetchJobApplicants();
};

onMounted(() => {
  fetchJobApplicants();
});

watch(searchQuery, () => {
  applyFiltersAndSearch();
});

watch(jobApplicantsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobApplicants.value = newData;
    console.log("Job Applicant List data updated:", jobApplicants.value);
  } else {
    jobApplicants.value = [];
    console.log("Job Applicant List data is null or not an array.");
  }
}, { immediate: true });

watch(jobApplicantsError, (newError) => {
  if (newError) {
    console.error("Error fetching data in JobApplicantListView:", newError);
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