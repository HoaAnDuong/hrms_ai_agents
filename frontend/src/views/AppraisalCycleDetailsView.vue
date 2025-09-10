<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">Performance Management</h1>
        <h2 id="i5fenh">Appraisal Cycle Details (Add/Edit)</h2>
        <!-- Appraisal Cycle Form -->
        <div class="appraisal-cycle-form">
          <!-- Appraisal Cycle Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-calendar-alt"></i> Cycle Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="cycle_name">Cycle Name</label>
                <input type="text" id="cycle_name" name="cycle_name" v-model="appraisalCycleDetails.cycle_name" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="appraisalCycleDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="status">Status</label>
                <select id="status" name="status" v-model="appraisalCycleDetails.status" class="shadow-border">
                  <option value="Not Started">Not Started</option>
                  <option value="In Progress">In Progress</option>
                  <option value="Completed">Completed</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="start_date">Start Date</label>
                <input type="date" id="start_date" name="start_date" v-model="appraisalCycleDetails.start_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="end_date">End Date</label>
                <input type="date" id="end_date" name="end_date" v-model="appraisalCycleDetails.end_date" class="shadow-border"/>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="description">Description</label>
                <textarea id="description" name="description" v-model="appraisalCycleDetails.description" class="shadow-border"></textarea>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="kra_evaluation_method">KRA Evaluation Method</label>
                <select id="kra_evaluation_method" name="kra_evaluation_method" v-model="appraisalCycleDetails.kra_evaluation_method" class="shadow-border">
                  <option value="Automated Based on Goal Progress">Automated Based on Goal Progress</option>
                  <option value="Manual Rating">Manual Rating</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column checkbox-group">
                <input type="checkbox" id="calculate_final_score_based_on_formula" name="calculate_final_score_based_on_formula" v-model="appraisalCycleDetails.calculate_final_score_based_on_formula"/>
                <label for="calculate_final_score_based_on_formula">Calculate Final Score Based on Formula</label>
              </div>
              <div class="form-group gjs-grid-column full-width" v-if="appraisalCycleDetails.calculate_final_score_based_on_formula">
                <label for="final_score_formula">Final Score Formula (Python Expression)</label>
                <textarea id="final_score_formula" name="final_score_formula" v-model="appraisalCycleDetails.final_score_formula" class="shadow-border"></textarea>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="branch">Branch (Filter)</label>
                <select id="branch" name="branch" v-model="appraisalCycleDetails.branch" class="shadow-border">
                  <option v-for="branch in branchList" :key="branch.name" :value="branch.name">{{ branch.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="department">Department (Filter)</label>
                <select id="department" name="department" v-model="appraisalCycleDetails.department" class="shadow-border">
                  <option v-for="dept in departmentList" :key="dept.name" :value="dept.name">{{ dept.department_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation (Filter)</label>
                <select id="designation" name="designation" v-model="appraisalCycleDetails.designation" class="shadow-border">
                  <option v-for="desig in designationList" :key="desig.name" :value="desig.name">{{ desig.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <button type="button" class="secondary" @click="getEmployees"><i class="fa-solid fa-users"></i> Get Employees</button>
              </div>
            </div>
          </div>

          <!-- Child Tables -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-user-check"></i> Appraisees</h3>
            <div class="table-section shadow-border">
              <h4>Appraisees</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Employee</th>
                    <th>Employee Name</th>
                    <th>Appraisal Template</th>
                    <th>Department</th>
                    <th>Designation</th>
                    <th>Branch</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!appraisalCycleDetails.appraisees || appraisalCycleDetails.appraisees.length === 0">
                    <td colspan="7" style="text-align: center;">No appraisees added.</td>
                  </tr>
                  <tr v-for="(appraisee, index) in appraisalCycleDetails.appraisees" :key="appraisee.name || index">
                    <td>
                      <select v-model="appraisee.employee" class="shadow-border" @change="updateAppraiseeDetails(appraisee)">
                        <option v-for="emp in allEmployees" :key="emp.name" :value="emp.name">{{ emp.employee_name }}</option>
                      </select>
                    </td>
                    <td><input type="text" v-model="appraisee.employee_name" class="shadow-border" readonly/></td>
                    <td>
                      <select v-model="appraisee.appraisal_template" class="shadow-border">
                        <option v-for="template in appraisalTemplates" :key="template.name" :value="template.name">{{ template.name }}</option>
                      </select>
                    </td>
                    <td><input type="text" v-model="appraisee.department" class="shadow-border" readonly/></td>
                    <td><input type="text" v-model="appraisee.designation" class="shadow-border" readonly/></td>
                    <td><input type="text" v-model="appraisee.branch" class="shadow-border" readonly/></td>
                    <td><button type="button" class="danger-small" @click="removeAppraisee(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addAppraisee"><i class="fa-solid fa-plus"></i> Add Appraisee</button>
            </div>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteAppraisalCycle" v-if="isEditMode"><i class="fa-solid fa-trash"></i> Delete Cycle</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveAppraisalCycle"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button" @click="goToAppraisalList">Appraisals</button>
        <button type="button" class="active">Appraisal Cycles</button>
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

const appraisalCycleDetails = ref({
  cycle_name: '',
  company: '',
  status: 'Not Started',
  start_date: '',
  end_date: '',
  description: '',
  kra_evaluation_method: 'Automated Based on Goal Progress',
  calculate_final_score_based_on_formula: 0,
  final_score_formula: '',
  branch: '',
  department: '',
  designation: '',
  appraisees: [],
});

const route = useRoute();
const router = useRouter();
const appraisalCycleName = ref(route.params.name);
const isEditMode = computed(() => !!appraisalCycleName.value);


const companyList = ref([]);
const branchList = ref([]);
const departmentList = ref([]);
const designationList = ref([]);
const allEmployees = ref([]);
const appraisalTemplates = ref([]);

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: appraisalCycleDetailsData, error: appraisalCycleDetailsError, isFetching: isFetchingAppraisalCycleDetails, execute: fetchAppraisalCycleDetails } = useFrappeFetch(() => appraisalCycleName.value ? `/api/resource/Appraisal Cycle/${appraisalCycleName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'appraisal cycle details'),
});

const { data: companyListData, error: companyListError, isFetching: isFetchingCompanyList, execute: fetchCompanyList } = useFrappeFetch('/api/resource/Company?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'company list'),
});

const { data: branchListData, error: branchListError, isFetching: isFetchingBranchList, execute: fetchBranchList } = useFrappeFetch('/api/resource/Branch?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'branch list'),
});

const { data: departmentListData, error: departmentListError, isFetching: isFetchingDepartmentList, execute: fetchDepartmentList } = useFrappeFetch('/api/resource/Department?fields=["name","department_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'department list'),
});

const { data: designationListData, error: designationListError, isFetching: isFetchingDesignationList, execute: fetchDesignationList } = useFrappeFetch('/api/resource/Designation?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'designation list'),
});

const { data: allEmployeeListData, error: allEmployeeListError, isFetching: isFetchingAllEmployeeList, execute: fetchAllEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name","department","designation","branch"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'all employee list'),
});

const { data: appraisalTemplateListData, error: appraisalTemplateListError, isFetching: isFetchingAppraisalTemplateList, execute: fetchAppraisalTemplateList } = useFrappeFetch('/api/resource/Appraisal Template?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'appraisal template list'),
});

const saveAppraisalCycleData = ref(null);
const saveAppraisalCycleError = ref(null);
const isSavingAppraisalCycle = ref(false);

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

    if (appraisalCycleName.value) {
      // Existing document: fetch full details
      await fetchAppraisalCycleDetails();
      // The watch(appraisalCycleDetailsData) will handle merging fetched data into appraisalCycleDetails.value
    } else {
      // New document: reset to default empty state
      appraisalCycleDetails.value = {
        cycle_name: '',
        company: '',
        status: 'Not Started',
        start_date: '',
        end_date: '',
        description: '',
        kra_evaluation_method: 'Automated Based on Goal Progress',
        calculate_final_score_based_on_formula: 0,
        final_score_formula: '',
        branch: '',
        department: '',
        designation: '',
        appraisees: [],
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          appraisalCycleDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Appraisal Cycle Details updated with query data:", appraisalCycleDetails.value);
    }
    
    // Fetch all dropdown data on mount
    await fetchCompanyList();
    await fetchBranchList();
    await fetchDepartmentList();
    await fetchDesignationList();
    await fetchAllEmployeeList();
    await fetchAppraisalTemplateList();
  } catch (error) {
    console.error("Error fetching data in AppraisalCycleDetailsView:", error);
  }
};

const addAppraisee = () => {
  if (!appraisalCycleDetails.value.appraisees) {
    appraisalCycleDetails.value.appraisees = [];
  }
  appraisalCycleDetails.value.appraisees.push({
    employee: '',
    employee_name: '',
    appraisal_template: '',
    department: '',
    designation: '',
    branch: '',
    doctype: 'Appraisee',
    parentfield: 'appraisees',
    parenttype: 'Appraisal Cycle',
    idx: appraisalCycleDetails.value.appraisees.length + 1,
  });
};

const removeAppraisee = (index) => {
  appraisalCycleDetails.value.appraisees.splice(index, 1);
};

const updateAppraiseeDetails = (appraisee) => {
  const selectedEmployee = allEmployees.value.find(emp => emp.name === appraisee.employee);
  if (selectedEmployee) {
    appraisee.employee_name = selectedEmployee.employee_name;
    appraisee.department = selectedEmployee.department;
    appraisee.designation = selectedEmployee.designation;
    appraisee.branch = selectedEmployee.branch;
  } else {
    appraisee.employee_name = '';
    appraisee.department = '';
    appraisee.designation = '';
    appraisee.branch = '';
  }
};

const getEmployees = async () => {
  // This function would typically call a Frappe method to fetch employees based on filters
  // For now, it's a placeholder.
  alert("Fetching employees based on filters (Not implemented yet).");
};

const saveAppraisalCycle = async () => {
  if (!appraisalCycleDetails.value.cycle_name || !appraisalCycleDetails.value.company) {
    alert("Cycle Name and Company are required.");
    return;
  }

  isSavingAppraisalCycle.value = true;
  saveAppraisalCycleError.value = null;

  try {
    const url = appraisalCycleName.value
      ? `/api/resource/Appraisal Cycle/${appraisalCycleName.value}`
      : `/api/resource/Appraisal Cycle`;
    const method = appraisalCycleName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(appraisalCycleDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, appraisalCycleDetails.value);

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
    saveAppraisalCycleData.value = data;
    console.log("Appraisal Cycle saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveAppraisalCycleError.value = error;
    console.error("Error saving appraisal cycle:", error);
    alert("Error saving appraisal cycle: " + error.message);
  } finally {
    isSavingAppraisalCycle.value = false;
  }
};

const deleteAppraisalCycle = async () => {
  if (!confirm("Are you sure you want to delete this Appraisal Cycle?")) {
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

    const response = await fetch(`/api/resource/Appraisal Cycle/${appraisalCycleName.value}`, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    alert("Appraisal Cycle deleted successfully!");
    router.push({ name: 'appraisal-cycle-list' });
  } catch (error) {
    console.error("Error deleting appraisal cycle:", error);
    alert("Error deleting appraisal cycle: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'appraisal-cycle-list' });
};

const goToAppraisalList = () => {
  router.push({ name: 'appraisal-list' });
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

watch(appraisalCycleDetailsData, (newData) => {
  if (newData) {
    // Merge newData into appraisalCycleDetails.value instead of overwriting
    Object.assign(appraisalCycleDetails.value, newData);
    // Ensure child tables are initialized as arrays if they come as null/undefined
    if (!Array.isArray(appraisalCycleDetails.value.appraisees)) {
      appraisalCycleDetails.value.appraisees = [];
    }
    console.log("Appraisal Cycle Details data updated from API:", appraisalCycleDetails.value);
  } else {
    console.log("Appraisal Cycle Details data from API is null or empty.");
    // Do not clear appraisalCycleDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(companyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    companyList.value = newData;
  } else {
    companyList.value = [];
  }
}, { immediate: true });

watch(branchListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    branchList.value = newData;
  } else {
    branchList.value = [];
  }
}, { immediate: true });

watch(departmentListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    departmentList.value = newData;
  } else {
    departmentList.value = [];
  }
}, { immediate: true });

watch(designationListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    designationList.value = newData;
  } else {
    designationList.value = [];
  }
}, { immediate: true });

watch(allEmployeeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    allEmployees.value = newData;
  } else {
    allEmployees.value = [];
  }
}, { immediate: true });

watch(appraisalTemplateListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    appraisalTemplates.value = newData;
  } else {
    appraisalTemplates.value = [];
  }
}, { immediate: true });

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