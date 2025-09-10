<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Interview Details (Add/Edit)</h2>
        <!-- Interview Form -->
        <div class="interview-form">
          <!-- Interview Details Section -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-calendar-check"></i> Interview Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="interview_round">Interview Round</label>
                <select id="interview_round" name="interview_round" v-model="interviewDetails.interview_round" class="shadow-border" @change="fetchInterviewRoundDetails">
                  <option v-for="round in interviewRoundList" :key="round.name" :value="round.name">{{ round.round_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="job_applicant">Job Applicant</label>
                <select id="job_applicant" name="job_applicant" v-model="interviewDetails.job_applicant" class="shadow-border" @change="fetchJobApplicantDetails">
                  <option v-for="applicant in jobApplicantList" :key="applicant.name" :value="applicant.name">{{ applicant.applicant_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="job_opening">Job Opening (from Applicant)</label>
                <input type="text" id="job_opening" name="job_opening" v-model="interviewDetails.job_opening" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation (from Round)</label>
                <input type="text" id="designation" name="designation" v-model="interviewDetails.designation" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="resume_link">Resume Link (from Applicant)</label>
                <input type="url" id="resume_link" name="resume_link" v-model="interviewDetails.resume_link" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="status">Status</label>
                <select id="status" name="status" v-model="interviewDetails.status" class="shadow-border">
                  <option value="Pending">Pending</option>
                  <option value="Under Review">Under Review</option>
                  <option value="Cleared">Cleared</option>
                  <option value="Rejected">Rejected</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="scheduled_on">Scheduled On</label>
                <input type="date" id="scheduled_on" name="scheduled_on" v-model="interviewDetails.scheduled_on" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="from_time">From Time</label>
                <input type="time" id="from_time" name="from_time" v-model="interviewDetails.from_time" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="to_time">To Time</label>
                <input type="time" id="to_time" name="to_time" v-model="interviewDetails.to_time" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <input type="checkbox" id="reminded" name="reminded" v-model="interviewDetails.reminded"/>
                <label for="reminded">Reminded</label>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="amended_from">Amended From</label>
                <select id="amended_from" name="amended_from" v-model="interviewDetails.amended_from" class="shadow-border">
                  <option v-for="int in interviewList" :key="int.name" :value="int.name">{{ int.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Interview Details Table -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-users"></i> Interview Details (Interviewers)</h3>
            <button type="button" class="button primary small-button" @click="addInterviewerDetail"><i class="fa-solid fa-plus"></i> Add Interviewer</button>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th>Interviewer (User)</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(detail, index) in interviewDetails.interview_details" :key="index">
                  <td>
                    <select v-model="detail.interviewer" class="shadow-border">
                      <option v-for="user in userList" :key="user.name" :value="user.name">{{ user.full_name }}</option>
                    </select>
                  </td>
                  <td class="actions">
                    <a href="#" title="Remove" class="delete" @click.prevent="removeInterviewerDetail(index)"><i class="fa-solid fa-trash"></i></a>
                  </td>
                </tr>
                <tr v-if="!interviewDetails.interview_details || interviewDetails.interview_details.length === 0">
                  <td colspan="2" style="text-align: center;">No interviewers added for this interview.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Ratings Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-star-half-alt"></i> Ratings</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="expected_average_rating">Expected Average Rating (from Round)</label>
                <input type="number" id="expected_average_rating" name="expected_average_rating" v-model.number="interviewDetails.expected_average_rating" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="average_rating">Obtained Average Rating</label>
                <input type="number" id="average_rating" name="average_rating" v-model.number="interviewDetails.average_rating" min="1" max="5" class="shadow-border"/>
              </div>
            </div>
          </div>

          <!-- Interview Summary Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-file-lines"></i> Interview Summary</h3>
            <div class="form-group full-width">
              <label for="interview_summary">Interview Summary</label>
              <textarea id="interview_summary" name="interview_summary" v-model="interviewDetails.interview_summary" class="shadow-border" rows="5"></textarea>
            </div>
          </div>

          <!-- Interview Overview Dashboard -->
          <div v-if="!isFetchingInterviewDetails && !interviewDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Interview Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="interviewStatusChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="averageRatingChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="interviewersCountChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingInterviewDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading interview overview...</p>
          </div>
          <div v-else-if="interviewDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading interview overview: {{ interviewDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteInterview" v-if="interviewName"><i class="fa-solid fa-trash"></i> Delete Interview</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveInterview"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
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

const interviewDetails = ref({
  name: '',
  interview_round: '',
  job_applicant: '',
  job_opening: '',
  designation: '',
  resume_link: '',
  status: 'Pending',
  scheduled_on: null,
  from_time: null,
  to_time: null,
  interview_details: [], // Child table for interviewers
  expected_average_rating: 0,
  average_rating: 0,
  interview_summary: '',
  reminded: 0,
  amended_from: '',
  feedback_html: '',
});

const route = useRoute();
const interviewName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: interviewData, error: interviewDetailsError, isFetching: isFetchingInterviewDetails, execute: fetchInterviewDetails } = useFrappeFetch(() => interviewName.value ? `/api/resource/Interview/${interviewName.value}?fields=["*","interview_details.*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'interview details'),
});

const { data: interviewRoundListData, error: interviewRoundListError, isFetching: isFetchingInterviewRoundList, execute: fetchInterviewRoundList } = useFrappeFetch('/api/resource/Interview Round?fields=["name","round_name","designation","expected_average_rating"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'interview round list'),
});

const { data: jobApplicantListData, error: jobApplicantListError, isFetching: isFetchingJobApplicantList, execute: fetchJobApplicantList } = useFrappeFetch('/api/resource/Job Applicant?fields=["name","applicant_name","job_title","resume_link"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job applicant list'),
});

const { data: userListData, error: userListError, isFetching: isFetchingUserList, execute: fetchUserList } = useFrappeFetch('/api/resource/User?fields=["name","full_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'user list'),
});

const { data: interviewListForAmendedFromData, error: interviewListForAmendedFromError, isFetching: isFetchingInterviewListForAmendedFrom, execute: fetchInterviewListForAmendedFrom } = useFrappeFetch('/api/resource/Interview?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'interview list for amended from'),
});

const interviewRoundList = ref([]);
const jobApplicantList = ref([]);
const userList = ref([]);
const interviewList = ref([]);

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

    if (interviewName.value) {
      // Existing document: fetch full details
      await fetchInterviewDetails();
      console.log("Interview Details fetched:", interviewData.value);
    } else {
      // New document: reset to default empty state
      interviewDetails.value = {
        name: '',
        interview_round: '',
        job_applicant: '',
        job_opening: '',
        designation: '',
        resume_link: '',
        status: 'Pending',
        scheduled_on: null,
        from_time: null,
        to_time: null,
        interview_details: [],
        expected_average_rating: 0,
        average_rating: 0,
        interview_summary: '',
        reminded: 0,
        amended_from: '',
        feedback_html: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          interviewDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Interview Details updated with query data:", interviewDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchInterviewRoundList();
    await fetchJobApplicantList();
    await fetchUserList();
    await fetchInterviewListForAmendedFrom();
  } catch (error) {
    console.error("Error fetching data in InterviewDetailsView:", error);
  }
};

const fetchInterviewRoundDetails = () => {
  if (interviewDetails.value.interview_round) {
    const round = interviewRoundList.value.find(r => r.name === interviewDetails.value.interview_round);
    if (round) {
      interviewDetails.value.designation = round.designation;
      interviewDetails.value.expected_average_rating = round.expected_average_rating;
    }
  } else {
    interviewDetails.value.designation = '';
    interviewDetails.value.expected_average_rating = 0;
  }
};

const fetchJobApplicantDetails = () => {
  if (interviewDetails.value.job_applicant) {
    const applicant = jobApplicantList.value.find(a => a.name === interviewDetails.value.job_applicant);
    if (applicant) {
      interviewDetails.value.job_opening = applicant.job_title;
      interviewDetails.value.resume_link = applicant.resume_link;
    }
  } else {
    interviewDetails.value.job_opening = '';
    interviewDetails.value.resume_link = '';
  }
};

const addInterviewerDetail = () => {
  interviewDetails.value.interview_details.push({ interviewer: '' });
};

const removeInterviewerDetail = (index) => {
  interviewDetails.value.interview_details.splice(index, 1);
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  interviewName.value = newName;
  fetchData();
});

watch(interviewData, (newData) => {
  if (newData) {
    // Merge newData into interviewDetails.value instead of overwriting
    Object.assign(interviewDetails.value, newData);
    fetchInterviewRoundDetails(); // Update designation and expected rating on load
    fetchJobApplicantDetails(); // Update job opening and resume link on load
    console.log("Interview Details data updated from API:", interviewDetails.value);
  } else {
    console.log("Interview Details data from API is null or empty.");
    // Do not clear interviewDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(interviewRoundListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    interviewRoundList.value = newData;
    fetchInterviewRoundDetails(); // Update if interview round list loads after interview data
  } else {
    interviewRoundList.value = [];
  }
}, { immediate: true });

watch(jobApplicantListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobApplicantList.value = newData;
    fetchJobApplicantDetails(); // Update if job applicant list loads after interview data
  } else {
    jobApplicantList.value = [];
  }
}, { immediate: true });

watch(userListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    userList.value = newData;
  } else {
    userList.value = [];
  }
}, { immediate: true });

watch(interviewListForAmendedFromData, (newData) => {
  if (newData && Array.isArray(newData)) {
    interviewList.value = newData;
  } else {
    interviewList.value = [];
  }
}, { immediate: true });


const saveInterview = async () => {
  if (!interviewDetails.value.interview_round || !interviewDetails.value.job_applicant || !interviewDetails.value.status || !interviewDetails.value.scheduled_on) {
    alert("Interview Round, Job Applicant, Status, and Scheduled On are required.");
    return;
  }

  try {
    const url = interviewName.value
      ? `/api/resource/Interview/${interviewName.value}`
      : `/api/resource/Interview`;
    const method = interviewName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(interviewDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, interviewDetails.value);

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
    console.log("Interview saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving interview:", error);
    alert("Error saving interview: " + error.message);
  }
};

const deleteInterview = async () => {
  if (!confirm("Are you sure you want to delete this Interview?")) {
    return;
  }

  try {
    const url = `/api/resource/Interview/${interviewName.value}`;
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

    console.log("Interview deleted successfully.");
    router.push({ name: 'interview-list' });

  } catch (error) {
    console.error("Error deleting interview:", error);
    alert("Error deleting interview: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'interview-list' });
};

const interviewStatusChartOptions = computed(() => {
  const data = {};
  if (interviewDetails.value.status) {
    data[interviewDetails.value.status] = (data[interviewDetails.value.status] || 0) + 1;
  } else {
    data['Unknown'] = (data['Unknown'] || 0) + 1;
  }
  return getPieChartOptions(
    'Interview Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const averageRatingChartOptions = computed(() => {
  const rating = interviewDetails.value.average_rating;
  const data = [
    { name: 'Obtained Average Rating', value: rating }
  ];

  return {
    title: {
      text: 'Obtained Average Rating',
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
        name: 'Obtained Average Rating',
        type: 'bar',
        data: data.map(item => item.value),
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const interviewersCountChartOptions = computed(() => {
  const count = interviewDetails.value.interview_details ? interviewDetails.value.interview_details.length : 0;
  const data = [
    { name: 'Number of Interviewers', value: count }
  ];

  return {
    title: {
      text: 'Number of Interviewers',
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
      data: ['Interviewers'],
      axisLabel: {
        rotate: 0,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Count'
    },
    series: [
      {
        name: 'Number of Interviewers',
        type: 'bar',
        data: data.map(item => item.value),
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
.dashboard-item:nth-child(n+3):not(.full-width-chart) {
  position: relative;
  padding-bottom: 56.25%; /* 16:9 Aspect Ratio (9 / 16 * 100%) */
  height: auto; /* Allow height to be determined by content or explicit setting */
  overflow: hidden; /* Hide content that overflows the aspect ratio box */
  background-color: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 8px;
}

/* Ensure ECharts container fills the aspect ratio box */
.dashboard-item:nth-child(n+3):not(.full-width-chart) .echarts-container {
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