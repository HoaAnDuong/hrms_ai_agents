<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Interview Feedback Details (Add/Edit)</h2>
        <!-- Interview Feedback Form -->
        <div class="interview-feedback-form">
          <!-- Details Section -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-comment-dots"></i> Feedback Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="interview">Interview</label>
                <select id="interview" name="interview" v-model="interviewFeedbackDetails.interview" class="shadow-border" @change="fetchInterviewDetails">
                  <option v-for="int in interviewList" :key="int.name" :value="int.name">{{ int.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="interview_round">Interview Round (from Interview)</label>
                <input type="text" id="interview_round" name="interview_round" v-model="interviewFeedbackDetails.interview_round" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="job_applicant">Job Applicant (from Interview)</label>
                <input type="text" id="job_applicant" name="job_applicant" v-model="interviewFeedbackDetails.job_applicant" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="interviewer">Interviewer (User)</label>
                <select id="interviewer" name="interviewer" v-model="interviewFeedbackDetails.interviewer" class="shadow-border">
                  <option v-for="user in userList" :key="user.name" :value="user.name">{{ user.full_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="result">Result</label>
                <select id="result" name="result" v-model="interviewFeedbackDetails.result" class="shadow-border">
                  <option value="Cleared">Cleared</option>
                  <option value="Rejected">Rejected</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="average_rating">Average Rating</label>
                <input type="number" id="average_rating" name="average_rating" v-model.number="interviewFeedbackDetails.average_rating" min="1" max="5" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="amended_from">Amended From</label>
                <select id="amended_from" name="amended_from" v-model="interviewFeedbackDetails.amended_from" class="shadow-border">
                  <option v-for="feedback in interviewFeedbackList" :key="feedback.name" :value="feedback.name">{{ feedback.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Skill Assessment Table -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-star"></i> Skill Assessment</h3>
            <button type="button" class="button primary small-button" @click="addSkillAssessment"><i class="fa-solid fa-plus"></i> Add Skill Assessment</button>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th>Skill</th>
                  <th>Rating (1-5)</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(skill, index) in interviewFeedbackDetails.skill_assessment" :key="index">
                  <td>
                    <select v-model="skill.skill" class="shadow-border">
                      <option v-for="s in skillList" :key="s.name" :value="s.name">{{ s.name }}</option>
                    </select>
                  </td>
                  <td><input type="number" v-model.number="skill.rating" min="1" max="5" class="shadow-border"/></td>
                  <td class="actions">
                    <a href="#" title="Remove" class="delete" @click.prevent="removeSkillAssessment(index)"><i class="fa-solid fa-trash"></i></a>
                  </td>
                </tr>
                <tr v-if="!interviewFeedbackDetails.skill_assessment || interviewFeedbackDetails.skill_assessment.length === 0">
                  <td colspan="3" style="text-align: center;">No skill assessments added.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Feedback Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-comment"></i> Feedback</h3>
            <div class="form-group full-width">
              <label for="feedback">Feedback</label>
              <textarea id="feedback" name="feedback" v-model="interviewFeedbackDetails.feedback" class="shadow-border" rows="5"></textarea>
            </div>
          </div>

          <!-- Interview Feedback Overview Dashboard -->
          <div v-if="!isFetchingInterviewFeedbackDetails && !interviewFeedbackDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Interview Feedback Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="feedbackResultChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="averageRatingChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="skillAssessmentRatingsChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingInterviewFeedbackDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading interview feedback overview...</p>
          </div>
          <div v-else-if="interviewFeedbackDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading interview feedback overview: {{ interviewFeedbackDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteInterviewFeedback" v-if="interviewFeedbackName"><i class="fa-solid fa-trash"></i> Delete Interview Feedback</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveInterviewFeedback"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Interviews</button>
        <button type="button" class="active">Interview Feedbacks</button>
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
import { useRoute, useRouter } from 'vue-router';
import EChartsWrapper from '../components/EChartsWrapper.vue';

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

const interviewFeedbackDetails = ref({
  name: '',
  interview: '',
  interview_round: '',
  job_applicant: '',
  interviewer: '',
  result: 'Cleared',
  skill_assessment: [],
  average_rating: 0,
  feedback: '',
  amended_from: '',
});

const route = useRoute();
const interviewFeedbackName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: interviewFeedbackData, error: interviewFeedbackDetailsError, isFetching: isFetchingInterviewFeedbackDetails, execute: fetchInterviewFeedbackDetails } = useFrappeFetch(() => interviewFeedbackName.value ? `/api/resource/Interview Feedback/${interviewFeedbackName.value}?fields=["*","skill_assessment.*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'interview feedback details'),
});

const { data: interviewListData, error: interviewListError, isFetching: isFetchingInterviewList, execute: fetchInterviewList } = useFrappeFetch('/api/resource/Interview?fields=["name","interview_round","job_applicant"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'interview list'),
});

const { data: userListData, error: userListError, isFetching: isFetchingUserList, execute: fetchUserList } = useFrappeFetch('/api/resource/User?fields=["name","full_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'user list'),
});

const { data: skillListData, error: skillListError, isFetching: isFetchingSkillList, execute: fetchSkillList } = useFrappeFetch('/api/resource/Skill?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'skill list'),
});

const { data: interviewFeedbackListForAmendedFromData, error: interviewFeedbackListForAmendedFromError, isFetching: isFetchingInterviewFeedbackListForAmendedFrom, execute: fetchInterviewFeedbackListForAmendedFrom } = useFrappeFetch('/api/resource/Interview Feedback?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'interview feedback list for amended from'),
});

const interviewList = ref([]);
const userList = ref([]);
const skillList = ref([]);
const interviewFeedbackList = ref([]);

const fetchData = async () => {
  try {
    const initialDataFromQuery = route.query.initialData;
    let parsedInitialData = null;

    if (initialDataFromQuery) {
      try {
        parsedInitialData = JSON.parse(initialDataFromQuery);
        // Clear the query parameter after use to prevent re-initialization on refresh
        router.replace({ query: { ...route.query, initialData: undefined } });
      } catch (e) {
        console.error("Error parsing initialData from query:", e);
      }
    }

    if (interviewFeedbackName.value) {
      // Existing document: fetch full details
      await fetchInterviewFeedbackDetails();
      console.log("Interview Feedback Details fetched:", interviewFeedbackData.value);
    } else {
      // New document: reset to default empty state
      interviewFeedbackDetails.value = {
        name: '',
        interview: '',
        interview_round: '',
        job_applicant: '',
        interviewer: '',
        result: 'Cleared',
        skill_assessment: [],
        average_rating: 0,
        feedback: '',
        amended_from: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          interviewFeedbackDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Interview Feedback Details updated with query data:", interviewFeedbackDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchInterviewList();
    await fetchUserList();
    await fetchSkillList();
    await fetchInterviewFeedbackListForAmendedFrom();
  } catch (error) {
    console.error("Error fetching data in InterviewFeedbackDetailsView:", error);
  }
};

const fetchInterviewDetails = () => {
  if (interviewFeedbackDetails.value.interview) {
    const interview = interviewList.value.find(int => int.name === interviewFeedbackDetails.value.interview);
    if (interview) {
      interviewFeedbackDetails.value.interview_round = interview.interview_round;
      interviewFeedbackDetails.value.job_applicant = interview.job_applicant;
    }
  } else {
    interviewFeedbackDetails.value.interview_round = '';
    interviewFeedbackDetails.value.job_applicant = '';
  }
};

const addSkillAssessment = () => {
  if (!interviewFeedbackDetails.value.skill_assessment) {
    interviewFeedbackDetails.value.skill_assessment = [];
  }
  interviewFeedbackDetails.value.skill_assessment.push({
    skill: '',
    rating: 0,
    // Frappe child table fields
    doctype: 'Skill Assessment',
    parentfield: 'skill_assessment',
    parenttype: 'Interview Feedback',
    idx: interviewFeedbackDetails.value.skill_assessment.length + 1,
  });
};

const removeSkillAssessment = (index) => {
  interviewFeedbackDetails.value.skill_assessment.splice(index, 1);
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  interviewFeedbackName.value = newName;
  fetchData();
});

watch(interviewFeedbackData, (newData) => {
  if (newData) {
    // Merge newData into interviewFeedbackDetails.value instead of overwriting
    Object.assign(interviewFeedbackDetails.value, newData);
    fetchInterviewDetails(); // Update interview round and job applicant on load
    console.log("Interview Feedback Details data updated from API:", interviewFeedbackDetails.value);
  } else {
    console.log("Interview Feedback Details data from API is null or empty.");
    // Do not clear interviewFeedbackDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(interviewListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    interviewList.value = newData;
    fetchInterviewDetails(); // Update if interview list loads after interview feedback data
  } else {
    interviewList.value = [];
  }
}, { immediate: true });

watch(userListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    userList.value = newData;
  } else {
    userList.value = [];
  }
}, { immediate: true });

watch(skillListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    skillList.value = newData;
  } else {
    skillList.value = [];
  }
}, { immediate: true });

watch(interviewFeedbackListForAmendedFromData, (newData) => {
  if (newData && Array.isArray(newData)) {
    interviewFeedbackList.value = newData;
  } else {
    interviewFeedbackList.value = [];
  }
}, { immediate: true });


const saveInterviewFeedback = async () => {
  if (!interviewFeedbackDetails.value.interview || !interviewFeedbackDetails.value.interviewer || !interviewFeedbackDetails.value.result) {
    alert("Interview, Interviewer, and Result are required.");
    return;
  }

  try {
    const url = interviewFeedbackName.value
      ? `/api/resource/Interview Feedback/${interviewFeedbackName.value}`
      : `/api/resource/Interview Feedback`;
    const method = interviewFeedbackName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(interviewFeedbackDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, interviewFeedbackDetails.value);

    const response = await fetch(url, {
      method: method,
      headers: headers,
      body: bodyContent,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log("Interview Feedback saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving interview feedback:", error);
    alert("Error saving interview feedback: " + error.message);
  }
};

const deleteInterviewFeedback = async () => {
  if (!confirm("Are you sure you want to delete this Interview Feedback?")) {
    return;
  }

  try {
    const url = `/api/resource/Interview Feedback/${interviewFeedbackName.value}`;
    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    const response = await fetch(url, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    console.log("Interview Feedback deleted successfully.");
    router.push({ name: 'interview-feedback-list' });

  } catch (error) {
    console.error("Error deleting interview feedback:", error);
    alert("Error deleting interview feedback: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'interview-feedback-list' });
};

const feedbackResultChartOptions = computed(() => {
  const data = {};
  if (interviewFeedbackDetails.value.result) {
    data[interviewFeedbackDetails.value.result] = (data[interviewFeedbackDetails.value.result] || 0) + 1;
  } else {
    data['Unknown'] = (data['Unknown'] || 0) + 1;
  }
  return getPieChartOptions(
    'Feedback Result',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const averageRatingChartOptions = computed(() => {
  const rating = interviewFeedbackDetails.value.average_rating;
  const data = [
    { name: 'Average Rating', value: rating }
  ];

  return {
    title: {
      text: 'Average Rating',
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c}'
    },
    xAxis: {
      type: 'category',
      data: ['Rating'],
      axisLabel: {
        rotate: 0,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Rating (1-5)',
      min: 0,
      max: 5
    },
    series: [
      {
        name: 'Average Rating',
        type: 'bar',
        data: data.map(item => item.value),
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const skillAssessmentRatingsChartOptions = computed(() => {
  const data = {};
  if (interviewFeedbackDetails.value.skill_assessment) {
    interviewFeedbackDetails.value.skill_assessment.forEach(skill => {
      const skillName = skill.skill || 'Unassigned';
      data[skillName] = (data[skillName] || 0) + (skill.rating || 0);
    });
  }

  const skills = Object.keys(data).sort();
  const totalRatings = skills.map(skill => data[skill]);

  return {
    title: {
      text: 'Skill Assessment Ratings',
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