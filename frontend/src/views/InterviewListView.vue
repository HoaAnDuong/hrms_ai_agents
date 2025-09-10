<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Interview List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Interviews..." class="shadow-border" v-model="searchQuery" @input="debouncedFetchInterviews"/>
          </div>
          <div class="buttons gjs-grid-column">
            <router-link :to="{ name: 'interview-form' }" class="button primary"><i class="fa-solid fa-plus"></i> Add Interview</router-link>
          </div>
        </div>
        <!-- Interview Overview Dashboard -->
        <div v-if="!isFetchingInterviews && !interviewsError && interviews.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Interview Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalInterviewsChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="interviewsByStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="interviewsByRoundChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="averageRatingDistributionChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingInterviews" class="form-section shadow-border">
          <p style="text-align: center;">Loading interview overview...</p>
        </div>
        <div v-else-if="interviewsError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading interview overview: {{ interviewsError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Interview Round</th>
              <th>Job Applicant</th>
              <th>Job Opening</th>
              <th>Status</th>
              <th>Scheduled On</th>
              <th>Average Rating</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetchingInterviews">
              <tr>
                <td colspan="7" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="interviewsError">
              <tr>
                <td colspan="7" style="text-align: center; color: red;">Error loading interviews: {{ interviewsError.message }}</td>
              </tr>
            </template>
            <template v-else-if="!interviews || interviews.length === 0">
              <tr>
                <td colspan="7" style="text-align: center;">No interviews found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="interview in interviews" :key="interview.name">
                <td>
                  <router-link :to="{ name: 'interview-details', params: { name: interview.name } }">{{ interview.interview_round }}</router-link>
                </td>
                <td>{{ interview.job_applicant }}</td>
                <td>{{ interview.job_opening }}</td>
                <td>{{ interview.status }}</td>
                <td>{{ interview.scheduled_on }}</td>
                <td>{{ interview.average_rating }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'interview-details', params: { name: interview.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                  <a href="#" title="Delete" class="delete"><i class="fa-solid fa-trash"></i></a>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button" class="active">Interviews</button>
        <button type="button">Interview Rounds</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="18" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const interviews = ref([]);
const searchQuery = ref('');

const { data: interviewsData, error: interviewsError, isFetching: isFetchingInterviews, execute: fetchInterviews } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/Interview?fields=["name","interview_round","job_applicant","job_opening","status","scheduled_on","average_rating"]&limit_page_length=100';
    if (searchQuery.value) {
      url += `&filters=[["job_applicant", "like", "%${searchQuery.value}%"]]`;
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

const debouncedFetchInterviews = debounce(fetchInterviews, 300); // Debounce by 300ms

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

const totalInterviewsChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Interviews',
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
            value: interviews.value.length,
            name: 'Interviews',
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

const interviewsByStatusChartOptions = computed(() => {
  const data = {};
  interviews.value.forEach(interview => {
    const status = interview.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return getPieChartOptions(
    'Interviews by Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const interviewsByRoundChartOptions = computed(() => {
  const data = {};
  interviews.value.forEach(interview => {
    const round = interview.interview_round || 'Unknown';
    data[round] = (data[round] || 0) + 1;
  });
  return getPieChartOptions(
    'Interviews by Round',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const averageRatingDistributionChartOptions = computed(() => {
  const data = { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 };
  interviews.value.forEach(interview => {
    const rating = interview.average_rating;
    if (rating >= 1 && rating <= 5) {
      data[rating]++;
    }
  });

  const ratings = Object.keys(data).sort();
  const counts = ratings.map(rating => data[rating]);

  return {
    title: {
      text: 'Average Rating Distribution',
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
      name: 'Number of Interviews'
    },
    series: [
      {
        name: 'Interviews',
        type: 'bar',
        data: counts,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

onMounted(() => {
  debouncedFetchInterviews();
});

watch(searchQuery, () => {
  debouncedFetchInterviews();
});

watch(interviewsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    interviews.value = newData;
    console.log("Interview List data updated:", interviews.value);
  } else {
    interviews.value = [];
    console.log("Interview List data is null or not an array.");
  }
}, { immediate: true });

watch(interviewsError, (newError) => {
  if (newError) {
    console.error("Error fetching data in InterviewListView:", newError);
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