<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Interview Feedback List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Interview Feedbacks..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <router-link :to="{ name: 'interview-feedback-form' }" class="button primary"><i class="fa-solid fa-plus"></i> Add Interview Feedback</router-link>
          </div>
        </div>
        <!-- Interview Feedback Overview Dashboard -->
        <div v-if="!isFetchingInterviewFeedbacks && !interviewFeedbacksError && interviewFeedbacks.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Interview Feedback Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalInterviewFeedbacksChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="interviewFeedbackResultsChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="averageSkillRatingChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="skillAssessmentDistributionChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingInterviewFeedbacks" class="form-section shadow-border">
          <p style="text-align: center;">Loading interview feedback overview...</p>
        </div>
        <div v-else-if="interviewFeedbacksError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading interview feedback overview: {{ interviewFeedbacksError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Interview</th>
              <th>Interview Round</th>
              <th>Job Applicant</th>
              <th>Interviewer</th>
              <th>Result</th>
              <th>Average Rating</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetchingInterviewFeedbacks">
              <tr>
                <td colspan="7" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="interviewFeedbacksError">
              <tr>
                <td colspan="7" style="text-align: center; color: red;">Error loading interview feedbacks: {{ interviewFeedbacksError.message }}</td>
              </tr>
            </template>
            <template v-else-if="!interviewFeedbacks || interviewFeedbacks.length === 0">
              <tr>
                <td colspan="7" style="text-align: center;">No interview feedbacks found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="feedback in interviewFeedbacks" :key="feedback.name">
                <td>
                  <router-link :to="{ name: 'interview-feedback-details', params: { name: feedback.name } }">{{ feedback.interview }}</router-link>
                </td>
                <td>{{ feedback.interview_round }}</td>
                <td>{{ feedback.job_applicant }}</td>
                <td>{{ feedback.interviewer }}</td>
                <td>{{ feedback.result }}</td>
                <td>{{ feedback.average_rating }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'interview-feedback-details', params: { name: feedback.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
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
    <TabSection :active_index="19" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const interviewFeedbacks = ref([]);
const searchQuery = ref('');
const { data: interviewFeedbacksData, error: interviewFeedbacksError, isFetching: isFetchingInterviewFeedbacks, execute: fetchInterviewFeedbacks } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/Interview Feedback?fields=["name","interview","interview_round","job_applicant","interviewer","result","average_rating","skill_assessment"]&limit_page_length=100';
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

const totalInterviewFeedbacksChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Interview Feedbacks',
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
            value: interviewFeedbacks.value.length,
            name: 'Interview Feedbacks',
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

const interviewFeedbackResultsChartOptions = computed(() => {
  const data = {};
  interviewFeedbacks.value.forEach(feedback => {
    const result = feedback.result || 'Unknown';
    data[result] = (data[result] || 0) + 1;
  });
  return getPieChartOptions(
    'Interview Feedback Results',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const averageSkillRatingChartOptions = computed(() => {
  const data = {};
  interviewFeedbacks.value.forEach(feedback => {
    const rating = feedback.average_rating;
    if (rating >= 1 && rating <= 5) {
      data[rating] = (data[rating] || 0) + 1;
    }
  });

  const ratings = Object.keys(data).sort();
  const counts = ratings.map(rating => data[rating]);

  return {
    title: {
      text: 'Average Skill Rating Distribution',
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
      name: 'Number of Feedbacks'
    },
    series: [
      {
        name: 'Feedbacks',
        type: 'bar',
        data: counts,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const skillAssessmentDistributionChartOptions = computed(() => {
  const data = {};
  interviewFeedbacks.value.forEach(feedback => {
    if (feedback.skill_assessment && Array.isArray(feedback.skill_assessment)) {
      feedback.skill_assessment.forEach(skill => {
        const skillName = skill.skill || 'Unassigned';
        data[skillName] = (data[skillName] || 0) + (skill.rating || 0); // Sum of ratings for each skill
      });
    }
  });

  const skills = Object.keys(data).sort();
  const totalRatings = skills.map(skill => data[skill]);

  return {
    title: {
      text: 'Skill Assessment Distribution (Total Ratings)',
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
      data: skills,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Total Rating Score'
    },
    series: [
      {
        name: 'Total Rating',
        type: 'bar',
        data: totalRatings,
        itemStyle: {
          color: '#91CC75'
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
  fetchInterviewFeedbacks();
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

onMounted(() => {
  fetchInterviewFeedbacks();
});

watch(searchQuery, () => {
  debouncedApplyFiltersAndSearch();
});

watch(interviewFeedbacksData, (newData) => {
  if (newData && Array.isArray(newData)) {
    interviewFeedbacks.value = newData;
    console.log("Interview Feedback List data updated:", interviewFeedbacks.value);
  } else {
    interviewFeedbacks.value = [];
    console.log("Interview Feedback List data is null or not an array.");
  }
}, { immediate: true });

watch(interviewFeedbacksError, (newError) => {
  if (newError) {
    console.error("Error fetching data in InterviewFeedbackListView:", newError);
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