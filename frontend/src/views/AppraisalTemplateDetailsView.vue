<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">Performance Management</h1>
        <h2 id="i5fenh">Appraisal Template Details (Add/Edit)</h2>
        <!-- Appraisal Template Form -->
        <div class="appraisal-template-form">
          <!-- Appraisal Template Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-file-alt"></i> Template Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="template_title">Template Title</label>
                <input type="text" id="template_title" name="template_title" v-model="appraisalTemplateDetails.template_title" class="shadow-border"/>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="description">Description</label>
                <textarea id="description" name="description" v-model="appraisalTemplateDetails.description" class="shadow-border"></textarea>
              </div>
            </div>
          </div>

          <!-- Child Tables -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-list-check"></i> KRAs</h3>
            <template v-if="isFetchingAppraisalTemplateDetails || isFetchingKRAList">
              <p style="text-align: center;">Loading KRAs...</p>
            </template>
            <template v-else-if="appraisalTemplateDetailsError || kraListError">
              <p style="text-align: center; color: red;">Error loading KRAs: {{ appraisalTemplateDetailsError?.message || kraListError?.message }}</p>
            </template>
            <template v-else-if="appraisalTemplateDetails">
              <div class="table-section shadow-border">
                <h4>Appraisal Template Goals</h4>
                <table class="data-table">
                  <thead>
                    <tr>
                      <th>KRA</th>
                      <th>Weightage (%)</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="!appraisalTemplateDetails.goals || appraisalTemplateDetails.goals.length === 0">
                      <td colspan="3" style="text-align: center;">No KRA records found.</td>
                    </tr>
                    <tr v-for="(goal, index) in appraisalTemplateDetails.goals" :key="goal.name || index">
                      <td>
                        <select v-model="goal.key_result_area" class="shadow-border">
                          <option v-for="kra in kras" :key="kra.name" :value="kra.name">{{ kra.name }}</option>
                        </select>
                      </td>
                      <td><input type="number" v-model="goal.per_weightage" class="shadow-border"/></td>
                      <td><button type="button" class="danger-small" @click="deleteGoalRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                    </tr>
                  </tbody>
                </table>
                <button type="button" class="primary-small" @click="addGoalRow"><i class="fa-solid fa-plus"></i> Add KRA</button>
              </div>
            </template>
          </div>

          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-star-half-alt"></i> Rating Criteria</h3>
            <template v-if="isFetchingAppraisalTemplateDetails || isFetchingEmployeeFeedbackCriteriaList">
              <p style="text-align: center;">Loading Rating Criteria...</p>
            </template>
            <template v-else-if="appraisalTemplateDetailsError || employeeFeedbackCriteriaListError">
              <p style="text-align: center; color: red;">Error loading Rating Criteria: {{ appraisalTemplateDetailsError?.message || employeeFeedbackCriteriaListError?.message }}</p>
            </template>
            <template v-else-if="appraisalTemplateDetails">
              <div class="table-section shadow-border">
                <h4>Employee Feedback Rating</h4>
                <table class="data-table">
                  <thead>
                    <tr>
                      <th>Criteria</th>
                      <th>Weightage (%)</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-if="!appraisalTemplateDetails.rating_criteria || appraisalTemplateDetails.rating_criteria.length === 0">
                      <td colspan="3" style="text-align: center;">No rating criteria records found.</td>
                    </tr>
                    <tr v-for="(criteria, index) in appraisalTemplateDetails.rating_criteria" :key="criteria.name || index">
                      <td>
                        <select v-model="criteria.criteria" class="shadow-border">
                          <option v-for="efc in employeeFeedbackCriterias" :key="efc.name" :value="efc.name">{{ efc.name }}</option>
                        </select>
                      </td>
                      <td><input type="number" v-model="criteria.per_weightage" class="shadow-border"/></td>
                      <td><button type="button" class="danger-small" @click="deleteRatingCriteriaRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                    </tr>
                  </tbody>
                </table>
                <button type="button" class="primary-small" @click="addRatingCriteriaRow"><i class="fa-solid fa-plus"></i> Add Rating Criteria</button>
              </div>
            </template>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteAppraisalTemplate" v-if="isEditMode"><i class="fa-solid fa-trash"></i> Delete Template</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveAppraisalTemplate"><i class="fa-solid fa-save"></i> Save</button>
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
        <button type="button" class="active">Appraisal Templates</button>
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

const appraisalTemplateDetails = ref({
  template_title: '',
  description: '',
  goals: [],
  rating_criteria: [],
});

const kras = ref([]);
const employeeFeedbackCriterias = ref([]);

const route = useRoute();
const router = useRouter();
const appraisalTemplateName = ref(route.params.name);
const isEditMode = computed(() => !!appraisalTemplateName.value);

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: appraisalTemplateDetailsData, error: appraisalTemplateDetailsError, isFetching: isFetchingAppraisalTemplateDetails, execute: fetchAppraisalTemplateDetails } = useFrappeFetch(() => appraisalTemplateName.value ? `/api/resource/Appraisal Template/${appraisalTemplateName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'appraisal template details'),
});


const { data: kraListData, error: kraListError, isFetching: isFetchingKRAList, execute: fetchKRAList } = useFrappeFetch('/api/resource/KRA?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false, // Prevent immediate execution
  onFetchError: (ctx) => handleFetchError(ctx, 'KRA list'),
});

const { data: employeeFeedbackCriteriaListData, error: employeeFeedbackCriteriaListError, isFetching: isFetchingEmployeeFeedbackCriteriaList, execute: fetchEmployeeFeedbackCriteriaList } = useFrappeFetch('/api/resource/Employee Feedback Criteria?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false, // Prevent immediate execution
  onFetchError: (ctx) => handleFetchError(ctx, 'employee feedback criteria list'),
});

const saveAppraisalTemplateData = ref(null);
const saveAppraisalTemplateError = ref(null);
const isSavingAppraisalTemplate = ref(false);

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

    if (appraisalTemplateName.value) {
      // Existing document: fetch full details
      await fetchAppraisalTemplateDetails();
      // The watch(appraisalTemplateDetailsData) will handle merging fetched data into appraisalTemplateDetails.value
    } else {
      // New document: reset to default empty state
      appraisalTemplateDetails.value = {
        template_title: '',
        description: '',
        goals: [],
        rating_criteria: [],
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          appraisalTemplateDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Appraisal Template Details updated with query data:", appraisalTemplateDetails.value);
    }
    
    // Fetch all dropdown data on mount
    fetchKRAList();
    fetchEmployeeFeedbackCriteriaList();
  } catch (error) {
    console.error("Error fetching data in AppraisalTemplateDetailsView:", error);
  }
};

const saveAppraisalTemplate = async () => {
  if (!appraisalTemplateDetails.value.template_title) {
    alert("Template Title is required.");
    return;
  }

  isSavingAppraisalTemplate.value = true;
  saveAppraisalTemplateError.value = null;

  try {
    const url = appraisalTemplateName.value
      ? `/api/resource/Appraisal Template/${appraisalTemplateName.value}`
      : `/api/resource/Appraisal Template`;
    const method = appraisalTemplateName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(appraisalTemplateDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, appraisalTemplateDetails.value);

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
    saveAppraisalTemplateData.value = data;
    console.log("Appraisal Template saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveAppraisalTemplateError.value = error;
    console.error("Error saving appraisal template:", error);
    alert("Error saving appraisal template: " + error.message);
  } finally {
    isSavingAppraisalTemplate.value = false;
  }
};

const deleteAppraisalTemplate = async () => {
  if (!confirm("Are you sure you want to delete this Appraisal Template?")) {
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

    const response = await fetch(`/api/resource/Appraisal Template/${appraisalTemplateName.value}`, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    alert("Appraisal Template deleted successfully!");
    router.push({ name: 'appraisal-template-list' });
  } catch (error) {
    console.error("Error deleting appraisal template:", error);
    alert("Error deleting appraisal template: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'appraisal-template-list' });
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

const goToEmployeePerformanceFeedbackList = () => {
  router.push({ name: 'employee-performance-feedback-list' });
};

onMounted(() => {
  fetchData();
});

watch(appraisalTemplateDetailsData, (newData) => {
  if (newData) {
    // Merge newData into appraisalTemplateDetails.value instead of overwriting
    Object.assign(appraisalTemplateDetails.value, newData);
    // Ensure child tables are initialized as arrays if they come as null/undefined
    if (!Array.isArray(appraisalTemplateDetails.value.goals)) {
      appraisalTemplateDetails.value.goals = [];
    }
    if (!Array.isArray(appraisalTemplateDetails.value.rating_criteria)) {
      appraisalTemplateDetails.value.rating_criteria = [];
    }
    console.log("Appraisal Template Details data updated from API:", appraisalTemplateDetails.value);
  } else {
    console.log("Appraisal Template Details data from API is null or empty.");
    // Do not clear appraisalTemplateDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(kraListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    kras.value = newData;
    console.log("KRA List data updated for dropdown:", kras.value);
  } else {
    kras.value = [];
    console.log("KRA List data for dropdown is null or not an array.");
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

// Add/Delete methods for child tables
const addGoalRow = () => {
  if (!appraisalTemplateDetails.value.goals) {
    appraisalTemplateDetails.value.goals = [];
  }
  appraisalTemplateDetails.value.goals.push({
    key_result_area: '',
    per_weightage: null,
    doctype: 'Appraisal Template Goal',
    parentfield: 'goals',
    parenttype: 'Appraisal Template',
    idx: appraisalTemplateDetails.value.goals.length + 1,
  });
};

const deleteGoalRow = (index) => {
  appraisalTemplateDetails.value.goals.splice(index, 1);
};

const addRatingCriteriaRow = () => {
  if (!appraisalTemplateDetails.value.rating_criteria) {
    appraisalTemplateDetails.value.rating_criteria = [];
  }
  appraisalTemplateDetails.value.rating_criteria.push({
    criteria: '',
    per_weightage: null,
    doctype: 'Employee Feedback Rating',
    parentfield: 'rating_criteria',
    parenttype: 'Appraisal Template',
    idx: appraisalTemplateDetails.value.rating_criteria.length + 1,
  });
};

const deleteRatingCriteriaRow = (index) => {
  appraisalTemplateDetails.value.rating_criteria.splice(index, 1);
};

</script>

<style scoped>
.table-section {
  margin-top: 20px; /* Adjust as needed */
  margin-bottom: 20px; /* Adjust as needed */
  padding: 10px;
  overflow-x: scroll;
}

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