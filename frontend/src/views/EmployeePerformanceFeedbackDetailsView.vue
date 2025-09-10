<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">Performance Management</h1>
        <h2 id="i5fenh">Employee Performance Feedback Details (Add/Edit)</h2>
        <!-- Employee Performance Feedback Form -->
        <div class="employee-performance-feedback-form">
          <!-- Employee Performance Feedback Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-comment-dots"></i> Feedback Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="employee">For Employee</label>
                <select id="employee" name="employee" v-model="feedbackDetails.employee" class="shadow-border" @change="updateEmployeeDetails">
                  <option v-for="employee in employeeList" :key="employee.name" :value="employee.name">{{ employee.employee_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="employee_name">Employee Name</label>
                <input type="text" id="employee_name" name="employee_name" v-model="feedbackDetails.employee_name" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="department">Department</label>
                <input type="text" id="department" name="department" v-model="feedbackDetails.department" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation</label>
                <input type="text" id="designation" name="designation" v-model="feedbackDetails.designation" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="feedbackDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="reviewer">Reviewer</label>
                <select id="reviewer" name="reviewer" v-model="feedbackDetails.reviewer" class="shadow-border" @change="updateReviewerDetails">
                  <option v-for="reviewer in employeeList" :key="reviewer.name" :value="reviewer.name">{{ reviewer.employee_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="reviewer_name">Reviewer Name</label>
                <input type="text" id="reviewer_name" name="reviewer_name" v-model="feedbackDetails.reviewer_name" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="reviewer_designation">Reviewer Designation</label>
                <input type="text" id="reviewer_designation" name="reviewer_designation" v-model="feedbackDetails.reviewer_designation" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="user">User</label>
                <input type="text" id="user" name="user" v-model="feedbackDetails.user" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="added_on">Added On</label>
                <input type="date" id="added_on" name="added_on" v-model="feedbackDetails.added_on" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="appraisal_cycle">Appraisal Cycle</label>
                <select id="appraisal_cycle" name="appraisal_cycle" v-model="feedbackDetails.appraisal_cycle" class="shadow-border">
                  <option v-for="cycle in appraisalCycleList" :key="cycle.name" :value="cycle.name">{{ cycle.cycle_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="appraisal">Appraisal</label>
                <select id="appraisal" name="appraisal" v-model="feedbackDetails.appraisal" class="shadow-border">
                  <option v-for="appraisal in appraisalList" :key="appraisal.name" :value="appraisal.name">{{ appraisal.naming_series }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="total_score">Total Score</label>
                <input type="number" id="total_score" name="total_score" v-model="feedbackDetails.total_score" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="amended_from">Amended From</label>
                <input type="text" id="amended_from" name="amended_from" v-model="feedbackDetails.amended_from" class="shadow-border"/>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="feedback">Feedback</label>
                <textarea id="feedback" name="feedback" v-model="feedbackDetails.feedback" class="shadow-border"></textarea>
              </div>
            </div>
          </div>

          <!-- Feedback Overview Dashboard -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Feedback Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="totalScoreChartOptions"
                />
              </div>
            </div>
          </div>

          <!-- Child Tables -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-star"></i> Feedback Ratings</h3>
            <div class="table-section shadow-border">
              <h4>Feedback Ratings</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Criteria</th>
                    <th>Weightage (%)</th>
                    <th>Rating</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!feedbackDetails.feedback_ratings || feedbackDetails.feedback_ratings.length === 0">
                    <td colspan="4" style="text-align: center;">No feedback ratings found.</td>
                  </tr>
                  <tr v-for="(rating, index) in feedbackDetails.feedback_ratings" :key="rating.name || index">
                    <td>
                      <select v-model="rating.criteria" class="shadow-border">
                        <option v-for="criteria in employeeFeedbackCriterias" :key="criteria.name" :value="criteria.name">{{ criteria.name }}</option>
                      </select>
                    </td>
                    <td><input type="number" v-model="rating.per_weightage" class="shadow-border"/></td>
                    <td><input type="number" v-model="rating.rating" class="shadow-border" min="1" max="5"/></td>
                    <td><button type="button" class="danger-small" @click="deleteFeedbackRatingRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addFeedbackRatingRow"><i class="fa-solid fa-plus"></i> Add Rating</button>
            </div>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteFeedback" v-if="isEditMode"><i class="fa-solid fa-trash"></i> Delete Feedback</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveFeedback"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button" @click="goToAppraisalList">Appraisals</button>
        <button type="button" @click="goToAppraisalCycleList">Appraisal Cycles</button>
        <button type="button" @click="goToGoalList">Goals</button>
        <button type="button" @click="goToKRAList">KRAs</button>
        <button type="button" @click="goToAppraisalTemplateList">Appraisal Templates</button>
        <button type="button" class="active">Employee Feedback</button>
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
import { useRoute, useRouter } from 'vue-router';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const feedbackDetails = ref({
  employee: '',
  employee_name: '',
  department: '',
  designation: '',
  company: '',
  reviewer: '',
  reviewer_name: '',
  reviewer_designation: '',
  user: '',
  added_on: '',
  appraisal_cycle: '',
  appraisal: '',
  feedback_ratings: [],
  total_score: null,
  feedback: '',
  amended_from: '',
});

const route = useRoute();
const router = useRouter();
const feedbackName = ref(route.params.name);
const isEditMode = computed(() => !!feedbackName.value);

const employeeList = ref([]);
const companyList = ref([]);
const appraisalCycleList = ref([]);
const appraisalList = ref([]);
const employeeFeedbackCriterias = ref([]);

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: feedbackDetailsData, error: feedbackDetailsError, isFetching: isFetchingFeedbackDetails, execute: fetchFeedbackDetails } = useFrappeFetch(() => feedbackName.value ? `/api/resource/Employee Performance Feedback/${feedbackName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'feedback details'),
});

const { data: employeeListData, error: employeeListError, isFetching: isFetchingEmployeeList, execute: fetchEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name","department","designation"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee list'),
});

const { data: companyListData, error: companyListError, isFetching: isFetchingCompanyList, execute: fetchCompanyList } = useFrappeFetch('/api/resource/Company?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'company list'),
});

const { data: appraisalCycleListData, error: appraisalCycleListError, isFetching: isFetchingAppraisalCycleList, execute: fetchAppraisalCycleList } = useFrappeFetch('/api/resource/Appraisal Cycle?fields=["name","cycle_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'appraisal cycle list'),
});

const { data: appraisalListData, error: appraisalListError, isFetching: isFetchingAppraisalList, execute: fetchAppraisalList } = useFrappeFetch('/api/resource/Appraisal?fields=["name","naming_series"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'appraisal list'),
});


const { data: employeeFeedbackCriteriaListData, error: employeeFeedbackCriteriaListError, isFetching: isFetchingEmployeeFeedbackCriteriaList, execute: fetchEmployeeFeedbackCriteriaList } = useFrappeFetch('/api/resource/Employee Feedback Criteria?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee feedback criteria list'),
});

const saveFeedbackData = ref(null);
const saveFeedbackError = ref(null);
const isSavingFeedback = ref(false);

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

    if (feedbackName.value) {
      // Existing document: fetch full details
      await fetchFeedbackDetails();
      // The watch(feedbackDetailsData) will handle merging fetched data into feedbackDetails.value
    } else {
      // New document: reset to default empty state
      feedbackDetails.value = {
        employee: '',
        employee_name: '',
        department: '',
        designation: '',
        company: '',
        reviewer: '',
        reviewer_name: '',
        reviewer_designation: '',
        user: '',
        added_on: '',
        appraisal_cycle: '',
        appraisal: '',
        feedback_ratings: [],
        total_score: null,
        feedback: '',
        amended_from: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          feedbackDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Employee Performance Feedback Details updated with query data:", feedbackDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchEmployeeList();
    await fetchCompanyList();
    await fetchAppraisalCycleList();
    await fetchAppraisalList();
    await fetchEmployeeFeedbackCriteriaList();
  } catch (error) {
    console.error("Error fetching data in EmployeePerformanceFeedbackDetailsView:", error);
  }
};

const updateEmployeeDetails = () => {
  const selectedEmployee = employeeList.value.find(emp => emp.name === feedbackDetails.value.employee);
  if (selectedEmployee) {
    feedbackDetails.value.employee_name = selectedEmployee.employee_name;
    feedbackDetails.value.department = selectedEmployee.department;
    feedbackDetails.value.designation = selectedEmployee.designation;
  } else {
    feedbackDetails.value.employee_name = '';
    feedbackDetails.value.department = '';
    feedbackDetails.value.designation = '';
  }
};

const updateReviewerDetails = () => {
  const selectedReviewer = employeeList.value.find(emp => emp.name === feedbackDetails.value.reviewer);
  if (selectedReviewer) {
    feedbackDetails.value.reviewer_name = selectedReviewer.employee_name;
    feedbackDetails.value.reviewer_designation = selectedReviewer.designation;
  } else {
    feedbackDetails.value.reviewer_name = '';
    feedbackDetails.value.reviewer_designation = '';
  }
};

const saveFeedback = async () => {
  if (!feedbackDetails.value.employee || !feedbackDetails.value.reviewer) {
    alert("Employee and Reviewer are required.");
    return;
  }

  isSavingFeedback.value = true;
  saveFeedbackError.value = null;

  try {
    const url = feedbackName.value
      ? `/api/resource/Employee Performance Feedback/${feedbackName.value}`
      : `/api/resource/Employee Performance Feedback`;
    const method = feedbackName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(feedbackDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, feedbackDetails.value);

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
    saveFeedbackData.value = data;
    console.log("Feedback saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveFeedbackError.value = error;
    console.error("Error saving feedback:", error);
    alert("Error saving feedback: " + error.message);
  } finally {
    isSavingFeedback.value = false;
  }
};

const deleteFeedback = async () => {
  if (!confirm("Are you sure you want to delete this Employee Performance Feedback?")) {
    return;
  }

  try {
    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    const response = await fetch(`/api/resource/Employee Performance Feedback/${feedbackName.value}`, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    alert("Employee Performance Feedback deleted successfully!");
    router.push({ name: 'employee-performance-feedback-list' });
  } catch (error) {
    console.error("Error deleting feedback:", error);
    alert("Error deleting feedback: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'employee-performance-feedback-list' });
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

onMounted(() => {
  fetchData();
});

watch(feedbackDetailsData, (newData) => {
  if (newData) {
    // Merge newData into feedbackDetails.value instead of overwriting
    Object.assign(feedbackDetails.value, newData);
    // Ensure child tables are initialized as arrays if they come as null/undefined
    if (!Array.isArray(feedbackDetails.value.feedback_ratings)) {
      feedbackDetails.value.feedback_ratings = [];
    }
    console.log("Employee Performance Feedback Details data updated from API:", feedbackDetails.value);
  } else {
    console.log("Employee Performance Feedback Details data from API is null or empty.");
    // Do not clear feedbackDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(employeeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeList.value = newData;
  } else {
    employeeList.value = [];
  }
}, { immediate: true });

watch(companyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    companyList.value = newData;
  } else {
    companyList.value = [];
  }
}, { immediate: true });

watch(appraisalCycleListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    appraisalCycleList.value = newData;
  } else {
    appraisalCycleList.value = [];
  }
}, { immediate: true });

watch(appraisalListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    appraisalList.value = newData;
  } else {
    appraisalList.value = [];
  }
}, { immediate: true });


watch(employeeFeedbackCriteriaListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeFeedbackCriterias.value = newData;
    console.log("Employee Feedback Criteria List data updated for dropdown:", employeeFeedbackCriterias.value);
  } else {
    employeeFeedbackCriterias.value = [];
    console.log("Employee Feedback Criteria List data for dropdown is null or not an array.");
  }
}, { immediate: true });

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

const totalScoreChartOptions = computed(() => {
  return getGaugeChartOptions('Total Score', feedbackDetails.value.total_score || 0, 100); // Assuming max score is 100
});

const addFeedbackRatingRow = () => {
  if (!feedbackDetails.value.feedback_ratings) {
    feedbackDetails.value.feedback_ratings = [];
  }
  feedbackDetails.value.feedback_ratings.push({
    criteria: '',
    per_weightage: null,
    rating: null,
    doctype: 'Employee Feedback Rating',
    parentfield: 'feedback_ratings',
    parenttype: 'Employee Performance Feedback',
    idx: feedbackDetails.value.feedback_ratings.length + 1,
  });
};

const deleteFeedbackRatingRow = (index) => {
  feedbackDetails.value.feedback_ratings.splice(index, 1);
};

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