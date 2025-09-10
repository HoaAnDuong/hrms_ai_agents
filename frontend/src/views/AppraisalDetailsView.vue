<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">Performance Management</h1>
        <h2 id="i5fenh">Appraisal Details (Add/Edit)</h2>
        <!-- Appraisal Form -->
        <div class="appraisal-form">
          <!-- Appraisal Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-clipboard-list"></i> Appraisal Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="naming_series">Appraisal ID</label>
                <input type="text" id="naming_series" name="naming_series" v-model="appraisalDetails.naming_series" class="shadow-border" :disabled="isEditMode"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="employee">Employee</label>
                <select id="employee" name="employee" v-model="appraisalDetails.employee" class="shadow-border" @change="updateEmployeeDetails">
                  <option v-for="employee in employeeList" :key="employee.name" :value="employee.name">{{ employee.employee_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="employee_name">Employee Name</label>
                <input type="text" id="employee_name" name="employee_name" v-model="appraisalDetails.employee_name" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="department">Department</label>
                <input type="text" id="department" name="department" v-model="appraisalDetails.department" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation</label>
                <input type="text" id="designation" name="designation" v-model="appraisalDetails.designation" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="appraisalDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="appraisal_cycle">Appraisal Cycle</label>
                <select id="appraisal_cycle" name="appraisal_cycle" v-model="appraisalDetails.appraisal_cycle" class="shadow-border">
                  <option v-for="cycle in appraisalCycleList" :key="cycle.name" :value="cycle.name">{{ cycle.cycle_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="start_date">Start Date</label>
                <input type="date" id="start_date" name="start_date" v-model="appraisalDetails.start_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="end_date">End Date</label>
                <input type="date" id="end_date" name="end_date" v-model="appraisalDetails.end_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="final_score">Final Score</label>
                <input type="number" id="final_score" name="final_score" v-model="appraisalDetails.final_score" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="appraisal_template">Appraisal Template</label>
                <select id="appraisal_template" name="appraisal_template" v-model="appraisalDetails.appraisal_template" class="shadow-border">
                  <option v-for="template in appraisalTemplateList" :key="template.name" :value="template.name">{{ template.template_title }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column checkbox-group">
                <input type="checkbox" id="rate_goals_manually" name="rate_goals_manually" v-model="appraisalDetails.rate_goals_manually"/>
                <label for="rate_goals_manually">Rate Goals Manually</label>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="goal_score_percentage">Goal Score (%)</label>
                <input type="number" id="goal_score_percentage" name="goal_score_percentage" v-model="appraisalDetails.goal_score_percentage" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="total_score">Total Score</label>
                <input type="number" id="total_score" name="total_score" v-model="appraisalDetails.total_score" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="avg_feedback_score">Avg Feedback Score</label>
                <input type="number" id="avg_feedback_score" name="avg_feedback_score" v-model="appraisalDetails.avg_feedback_score" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="amended_from">Amended From</label>
                <input type="text" id="amended_from" name="amended_from" v-model="appraisalDetails.amended_from" class="shadow-border"/>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="remarks">Remarks</label>
                <textarea id="remarks" name="remarks" v-model="appraisalDetails.remarks" class="shadow-border"></textarea>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="feedback_html">Feedback HTML</label>
                <textarea id="feedback_html" name="feedback_html" v-model="appraisalDetails.feedback_html" class="shadow-border"></textarea>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="reflections">Reflections</label>
                <textarea id="reflections" name="reflections" v-model="appraisalDetails.reflections" class="shadow-border"></textarea>
              </div>
            </div>
          </div>

          <!-- Appraisal Overview Dashboard -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Appraisal Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="finalScoreChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="goalScorePercentageChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="avgFeedbackScoreChartOptions"
                />
              </div>
            </div>
          </div>

          <!-- Child Tables -->
          <div class="form-section shadow-border" v-if="!appraisalDetails.rate_goals_manually">
            <h3><i class="fa-solid fa-list-check"></i> KRA vs Goals</h3>
            <div class="table-section shadow-border">
              <h4>Appraisal KRA</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>KRA</th>
                    <th>Weightage (%)</th>
                    <th>Goal Completion (%)</th>
                    <th>Goal Score (weighted)</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!appraisalDetails.appraisal_kra || appraisalDetails.appraisal_kra.length === 0">
                    <td colspan="5" style="text-align: center;">No KRA records found.</td>
                  </tr>
                  <tr v-for="(kra, index) in appraisalDetails.appraisal_kra" :key="kra.name || index">
                    <td>
                      <select v-model="kra.kra" class="shadow-border">
                        <option v-for="k in kraList" :key="k.name" :value="k.name">{{ k.name }}</option>
                      </select>
                    </td>
                    <td><input type="number" v-model="kra.per_weightage" class="shadow-border"/></td>
                    <td><input type="number" v-model="kra.goal_completion" class="shadow-border" readonly/></td>
                    <td><input type="number" v-model="kra.goal_score" class="shadow-border" readonly/></td>
                    <td><button type="button" class="danger-small" @click="deleteAppraisalKRARow(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addAppraisalKRARow"><i class="fa-solid fa-plus"></i> Add KRA</button>
            </div>
          </div>

          <div class="form-section shadow-border" v-if="appraisalDetails.rate_goals_manually">
            <h3><i class="fa-solid fa-bullseye"></i> Goals</h3>
            <div class="table-section shadow-border">
              <h4>Appraisal Goal</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Goal</th>
                    <th>Weightage (%)</th>
                    <th>Score (0-5)</th>
                    <th>Score Earned</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!appraisalDetails.goals || appraisalDetails.goals.length === 0">
                    <td colspan="5" style="text-align: center;">No goal records found.</td>
                  </tr>
                  <tr v-for="(goal, index) in appraisalDetails.goals" :key="goal.name || index">
                    <td><input type="text" v-model="goal.kra" class="shadow-border"/></td>
                    <td><input type="number" v-model="goal.per_weightage" class="shadow-border"/></td>
                    <td><input type="number" v-model="goal.score" class="shadow-border"/></td>
                    <td><input type="number" v-model="goal.score_earned" class="shadow-border" readonly/></td>
                    <td><button type="button" class="danger-small" @click="deleteAppraisalGoalRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addAppraisalGoalRow"><i class="fa-solid fa-plus"></i> Add Goal</button>
            </div>
          </div>

          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-star"></i> Self Ratings</h3>
            <div class="table-section shadow-border">
              <h4>Employee Feedback Rating</h4>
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
                  <tr v-if="!appraisalDetails.self_ratings || appraisalDetails.self_ratings.length === 0">
                    <td colspan="4" style="text-align: center;">No self ratings found.</td>
                  </tr>
                  <tr v-for="(rating, index) in appraisalDetails.self_ratings" :key="rating.name || index">
                    <td>
                      <select v-model="rating.criteria" class="shadow-border">
                        <option v-for="criteria in feedbackCriteriaList" :key="criteria.name" :value="criteria.name">{{ criteria.name }}</option>
                      </select>
                    </td>
                    <td><input type="number" v-model="rating.per_weightage" class="shadow-border"/></td>
                    <td><input type="number" v-model="rating.rating" class="shadow-border"/></td>
                    <td><button type="button" class="danger-small" @click="deleteSelfRatingRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addSelfRatingRow"><i class="fa-solid fa-plus"></i> Add Rating</button>
            </div>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteAppraisal" v-if="isEditMode"><i class="fa-solid fa-trash"></i> Delete Appraisal</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveAppraisal"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button" class="active">Appraisals</button>
        <button type="button" @click="goToAppraisalCycleList">Appraisal Cycles</button>
        <button type="button" @click="goToGoalList">Goals</button>
        <button type="button" @click="goToKRAList">KRAs</button>
        <button type="button" @click="goToAppraisalTemplateList">Appraisal Templates</button>
        <button type="button" @click="goToEmployeePerformanceFeedbackList">Employee Feedback</button>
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

const appraisalDetails = ref({
  naming_series: '',
  employee: '',
  employee_name: '',
  department: '',
  designation: '',
  employee_image: '',
  company: '',
  appraisal_cycle: '',
  start_date: '',
  end_date: '',
  final_score: null,
  appraisal_template: '',
  rate_goals_manually: 0,
  appraisal_kra: [],
  goal_score_percentage: null,
  goals: [],
  remarks: '',
  total_score: null,
  feedback_html: '',
  avg_feedback_score: null,
  self_ratings: [],
  self_score: null,
  reflections: '',
  amended_from: '',
});

const route = useRoute();
const router = useRouter();
const appraisalName = ref(route.params.name);
const isEditMode = computed(() => !!appraisalName.value);

const employeeList = ref([]);
const companyList = ref([]);
const appraisalCycleList = ref([]);
const appraisalTemplateList = ref([]);
const kraList = ref([]);
const feedbackCriteriaList = ref([]);

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: appraisalDetailsData, error: appraisalDetailsError, isFetching: isFetchingAppraisalDetails, execute: fetchAppraisalDetails } = useFrappeFetch(() => appraisalName.value ? `/api/resource/Appraisal/${appraisalName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'appraisal details'),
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

const { data: appraisalTemplateListData, error: appraisalTemplateListError, isFetching: isFetchingAppraisalTemplateList, execute: fetchAppraisalTemplateList } = useFrappeFetch('/api/resource/Appraisal Template?fields=["name","template_title"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'appraisal template list'),
});

const saveAppraisalData = ref(null);
const saveAppraisalError = ref(null);
const isSavingAppraisal = ref(false);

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

    if (appraisalName.value) {
      // Existing document: fetch full details
      await fetchAppraisalDetails();
      // The watch(appraisalDetailsData) will handle merging fetched data into appraisalDetails.value
    } else {
      // New document: reset to default empty state
      appraisalDetails.value = {
        naming_series: '',
        employee: '',
        employee_name: '',
        department: '',
        designation: '',
        employee_image: '',
        company: '',
        appraisal_cycle: '',
        start_date: '',
        end_date: '',
        final_score: null,
        appraisal_template: '',
        rate_goals_manually: 0,
        appraisal_kra: [],
        goal_score_percentage: null,
        goals: [],
        remarks: '',
        total_score: null,
        feedback_html: '',
        avg_feedback_score: null,
        self_ratings: [],
        self_score: null,
        reflections: '',
        amended_from: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          appraisalDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Appraisal Details updated with query data:", appraisalDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchEmployeeList();
    await fetchCompanyList();
    await fetchAppraisalCycleList();
    await fetchAppraisalTemplateList();
    await fetchKRAList();
    await fetchFeedbackCriteriaList();
  } catch (error) {
    console.error("Error fetching data in AppraisalDetailsView:", error);
  }
};

const addAppraisalKRARow = () => {
  if (!appraisalDetails.value.appraisal_kra) {
    appraisalDetails.value.appraisal_kra = [];
  }
  appraisalDetails.value.appraisal_kra.push({
    kra: '',
    per_weightage: null,
    goal_completion: null,
    goal_score: null,
    doctype: 'Appraisal KRA',
    parentfield: 'appraisal_kra',
    parenttype: 'Appraisal',
    idx: appraisalDetails.value.appraisal_kra.length + 1,
  });
};

const deleteAppraisalKRARow = (index) => {
  appraisalDetails.value.appraisal_kra.splice(index, 1);
};

const addAppraisalGoalRow = () => {
  if (!appraisalDetails.value.goals) {
    appraisalDetails.value.goals = [];
  }
  appraisalDetails.value.goals.push({
    kra: '', // This is 'Goal' in Appraisal Goal doctype
    per_weightage: null,
    score: null,
    score_earned: null,
    doctype: 'Appraisal Goal',
    parentfield: 'goals',
    parenttype: 'Appraisal',
    idx: appraisalDetails.value.goals.length + 1,
  });
};

const deleteAppraisalGoalRow = (index) => {
  appraisalDetails.value.goals.splice(index, 1);
};

const addSelfRatingRow = () => {
  if (!appraisalDetails.value.self_ratings) {
    appraisalDetails.value.self_ratings = [];
  }
  appraisalDetails.value.self_ratings.push({
    criteria: '',
    per_weightage: null,
    rating: null,
    doctype: 'Employee Feedback Rating',
    parentfield: 'self_ratings',
    parenttype: 'Appraisal',
    idx: appraisalDetails.value.self_ratings.length + 1,
  });
};

const deleteSelfRatingRow = (index) => {
  appraisalDetails.value.self_ratings.splice(index, 1);
};

const updateEmployeeDetails = () => {
  const selectedEmployee = employeeList.value.find(emp => emp.name === appraisalDetails.value.employee);
  if (selectedEmployee) {
    appraisalDetails.value.employee_name = selectedEmployee.employee_name;
    appraisalDetails.value.department = selectedEmployee.department;
    appraisalDetails.value.designation = selectedEmployee.designation;
  } else {
    appraisalDetails.value.employee_name = '';
    appraisalDetails.value.department = '';
    appraisalDetails.value.designation = '';
  }
};

const saveAppraisal = async () => {
  if (!appraisalDetails.value.employee || !appraisalDetails.value.appraisal_cycle) {
    alert("Employee and Appraisal Cycle are required.");
    return;
  }

  isSavingAppraisal.value = true;
  saveAppraisalError.value = null;

  try {
    const url = appraisalName.value
      ? `/api/resource/Appraisal/${appraisalName.value}`
      : `/api/resource/Appraisal`;
    const method = appraisalName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(appraisalDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, appraisalDetails.value);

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
    saveAppraisalData.value = data;
    console.log("Appraisal saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveAppraisalError.value = error;
    console.error("Error saving appraisal:", error);
    alert("Error saving appraisal: " + error.message);
  } finally {
    isSavingAppraisal.value = false;
  }
};

const deleteAppraisal = async () => {
  if (!confirm("Are you sure you want to delete this Appraisal?")) {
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

    const response = await fetch(`/api/resource/Appraisal/${appraisalName.value}`, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    alert("Appraisal deleted successfully!");
    router.push({ name: 'appraisal-list' });
  } catch (error) {
    console.error("Error deleting appraisal:", error);
    alert("Error deleting appraisal: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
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

const goToEmployeePerformanceFeedbackList = () => {
  router.push({ name: 'employee-performance-feedback-list' });
};

onMounted(() => {
  fetchData();
});

watch(appraisalDetailsData, (newData) => {
  if (newData) {
    // Merge newData into appraisalDetails.value instead of overwriting
    Object.assign(appraisalDetails.value, newData);
    // Ensure child tables are initialized as arrays if they come as null/undefined
    if (!Array.isArray(appraisalDetails.value.appraisal_kra)) {
      appraisalDetails.value.appraisal_kra = [];
    }
    if (!Array.isArray(appraisalDetails.value.goals)) {
      appraisalDetails.value.goals = [];
    }
    if (!Array.isArray(appraisalDetails.value.self_ratings)) {
      appraisalDetails.value.self_ratings = [];
    }
    console.log("Appraisal Details data updated from API:", appraisalDetails.value);
  } else {
    console.log("Appraisal Details data from API is null or empty.");
    // Do not clear appraisalDetails.value here, as it might have been pre-filled by initialData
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

watch(appraisalTemplateListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    appraisalTemplateList.value = newData;
  } else {
    appraisalTemplateList.value = [];
  }
}, { immediate: true });

const { data: kraListData, error: kraListError, isFetching: isFetchingKRAList, execute: fetchKRAList } = useFrappeFetch('/api/resource/KRA?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'KRA list'),
});

const { data: feedbackCriteriaListData, error: feedbackCriteriaListError, isFetching: isFetchingFeedbackCriteriaList, execute: fetchFeedbackCriteriaList } = useFrappeFetch('/api/resource/Employee Feedback Criteria?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'feedback criteria list'),
});

watch(kraListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    kraList.value = newData;
  } else {
    kraList.value = [];
  }
}, { immediate: true });

watch(feedbackCriteriaListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    feedbackCriteriaList.value = newData;
  } else {
    feedbackCriteriaList.value = [];
  }
}, { immediate: true });

watch(appraisalDetailsError, (newError) => {
  if (newError) {
    console.error("Error fetching appraisal details:", newError);
  }
});

watch(employeeListError, (newError) => {
  if (newError) {
    console.error("Error fetching employee list:", newError);
  }
});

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

const finalScoreChartOptions = computed(() => {
  return getGaugeChartOptions('Final Score', appraisalDetails.value.final_score || 0, 100); // Assuming max score is 100
});

const goalScorePercentageChartOptions = computed(() => {
  return getGaugeChartOptions('Goal Score (%)', appraisalDetails.value.goal_score_percentage || 0, 100);
});

const avgFeedbackScoreChartOptions = computed(() => {
  return getGaugeChartOptions('Avg Feedback Score', appraisalDetails.value.avg_feedback_score || 0, 5); // Assuming max feedback score is 5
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