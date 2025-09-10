<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">Performance Management</h1>
        <h2 id="i5fenh">Goal Details (Add/Edit)</h2>
        <!-- Goal Form -->
        <div class="goal-form">
          <!-- Goal Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-bullseye"></i> Goal Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="goal_name">Goal Name</label>
                <input type="text" id="goal_name" name="goal_name" v-model="goalDetails.goal_name" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column checkbox-group">
                <input type="checkbox" id="is_group" name="is_group" v-model="goalDetails.is_group"/>
                <label for="is_group">Is Group</label>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="parent_goal">Parent Goal</label>
                <select id="parent_goal" name="parent_goal" v-model="goalDetails.parent_goal" class="shadow-border">
                  <option v-for="goal in parentGoalList" :key="goal.name" :value="goal.name">{{ goal.goal_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="progress">Progress (%)</label>
                <input type="number" id="progress" name="progress" v-model="goalDetails.progress" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="status">Status</label>
                <select id="status" name="status" v-model="goalDetails.status" class="shadow-border">
                  <option value="Pending">Pending</option>
                  <option value="In Progress">In Progress</option>
                  <option value="Completed">Completed</option>
                  <option value="Archived">Archived</option>
                  <option value="Closed">Closed</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="employee">Employee</label>
                <select id="employee" name="employee" v-model="goalDetails.employee" class="shadow-border" @change="updateEmployeeDetails">
                  <option v-for="employee in employeeList" :key="employee.name" :value="employee.name">{{ employee.employee_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="employee_name">Employee Name</label>
                <input type="text" id="employee_name" name="employee_name" v-model="goalDetails.employee_name" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="goalDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="user">User</label>
                <input type="text" id="user" name="user" v-model="goalDetails.user" class="shadow-border" disabled/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="start_date">Start Date</label>
                <input type="date" id="start_date" name="start_date" v-model="goalDetails.start_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="end_date">End Date</label>
                <input type="date" id="end_date" name="end_date" v-model="goalDetails.end_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="appraisal_cycle">Appraisal Cycle</label>
                <select id="appraisal_cycle" name="appraisal_cycle" v-model="goalDetails.appraisal_cycle" class="shadow-border">
                  <option v-for="cycle in appraisalCycleList" :key="cycle.name" :value="cycle.name">{{ cycle.cycle_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="kra">KRA</label>
                <select id="kra" name="kra" v-model="goalDetails.kra" class="shadow-border">
                  <option v-for="kra_item in kraList" :key="kra_item.name" :value="kra_item.name">{{ kra_item.title }}</option>
                </select>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="description">Description</label>
                <textarea id="description" name="description" v-model="goalDetails.description" class="shadow-border"></textarea>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="lft">Left (lft)</label>
                <input type="number" id="lft" name="lft" v-model="goalDetails.lft" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="rgt">Right (rgt)</label>
                <input type="number" id="rgt" name="rgt" v-model="goalDetails.rgt" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="old_parent">Old Parent</label>
                <input type="text" id="old_parent" name="old_parent" v-model="goalDetails.old_parent" class="shadow-border"/>
              </div>
            </div>
          </div>

          <!-- Goal Overview Dashboard -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Goal Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="progressChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="statusChartOptions"
                />
              </div>
            </div>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteGoal" v-if="isEditMode"><i class="fa-solid fa-trash"></i> Delete Goal</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveGoal"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button" @click="goToAppraisalList">Appraisals</button>
        <button type="button" @click="goToAppraisalCycleList">Appraisal Cycles</button>
        <button type="button" class="active">Goals</button>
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

const goalDetails = ref({
  goal_name: '',
  is_group: 0,
  parent_goal: '',
  progress: null,
  status: 'Pending',
  employee: '',
  employee_name: '',
  company: '',
  user: '',
  start_date: '',
  end_date: '',
  appraisal_cycle: '',
  kra: '',
  description: '',
  lft: null,
  rgt: null,
  old_parent: '',
});

const route = useRoute();
const router = useRouter();
const goalName = ref(route.params.name);
const isEditMode = computed(() => !!goalName.value);

const employeeList = ref([]);
const companyList = ref([]);
const appraisalCycleList = ref([]);
const kraList = ref([]);
const parentGoalList = ref([]);

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: goalDetailsData, error: goalDetailsError, isFetching: isFetchingGoalDetails, execute: fetchGoalDetails } = useFrappeFetch(() => goalName.value ? `/api/resource/Goal/${goalName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'goal details'),
});

const { data: employeeListData, error: employeeListError, isFetching: isFetchingEmployeeList, execute: fetchEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name"]&limit_page_length=1000', {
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

const { data: kraListData, error: kraListError, isFetching: isFetchingKRAList, execute: fetchKRAList } = useFrappeFetch('/api/resource/Key Performance Indicator (KRA)?fields=["name","title"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'KRA list'),
});

const { data: parentGoalListData, error: parentGoalListError, isFetching: isFetchingParentGoalList, execute: fetchParentGoalList } = useFrappeFetch('/api/resource/Goal?fields=["name","goal_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'parent goal list'),
});

const saveGoalData = ref(null);
const saveGoalError = ref(null);
const isSavingGoal = ref(false);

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

    if (goalName.value) {
      // Existing document: fetch full details
      await fetchGoalDetails();
      // The watch(goalDetailsData) will handle merging fetched data into goalDetails.value
    } else {
      // New document: reset to default empty state
      goalDetails.value = {
        goal_name: '',
        is_group: 0,
        parent_goal: '',
        progress: null,
        status: 'Pending',
        employee: '',
        employee_name: '',
        company: '',
        user: '',
        start_date: '',
        end_date: '',
        appraisal_cycle: '',
        kra: '',
        description: '',
        lft: null,
        rgt: null,
        old_parent: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          goalDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Goal Details updated with query data:", goalDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchEmployeeList();
    await fetchCompanyList();
    await fetchAppraisalCycleList();
    await fetchKRAList();
    await fetchParentGoalList();
  } catch (error) {
    console.error("Error fetching data in GoalDetailsView:", error);
  }
};

const updateEmployeeDetails = () => {
  const selectedEmployee = employeeList.value.find(emp => emp.name === goalDetails.value.employee);
  if (selectedEmployee) {
    goalDetails.value.employee_name = selectedEmployee.employee_name;
    // Assuming user is the current logged in user, not directly from employee doctype
    // goalDetails.value.user = selectedEmployee.user;
  } else {
    goalDetails.value.employee_name = '';
    // goalDetails.value.user = '';
  }
};

const saveGoal = async () => {
  if (!goalDetails.value.goal_name || !goalDetails.value.employee) {
    alert("Goal Name and Employee are required.");
    return;
  }

  isSavingGoal.value = true;
  saveGoalError.value = null;

  try {
    const url = goalName.value
      ? `/api/resource/Goal/${goalName.value}`
      : `/api/resource/Goal`;
    const method = goalName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(goalDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, goalDetails.value);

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
    saveGoalData.value = data;
    console.log("Goal saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveGoalError.value = error;
    console.error("Error saving goal:", error);
    alert("Error saving goal: " + error.message);
  } finally {
    isSavingGoal.value = false;
  }
};

const deleteGoal = async () => {
  if (!confirm("Are you sure you want to delete this Goal?")) {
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

    const response = await fetch(`/api/resource/Goal/${goalName.value}`, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    alert("Goal deleted successfully!");
    router.push({ name: 'goal-list' });
  } catch (error) {
    console.error("Error deleting goal:", error);
    alert("Error deleting goal: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'goal-list' });
};

const goToAppraisalList = () => {
  router.push({ name: 'appraisal-list' });
};

const goToAppraisalCycleList = () => {
  router.push({ name: 'appraisal-cycle-list' });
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

watch(goalDetailsData, (newData) => {
  if (newData) {
    // Merge newData into goalDetails.value instead of overwriting
    Object.assign(goalDetails.value, newData);
    console.log("Goal Details data updated from API:", goalDetails.value);
  } else {
    console.log("Goal Details data from API is null or empty.");
    // Do not clear goalDetails.value here, as it might have been pre-filled by initialData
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

watch(kraListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    kraList.value = newData;
  } else {
    kraList.value = [];
  }
}, { immediate: true });

watch(parentGoalListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    parentGoalList.value = newData;
  } else {
    parentGoalList.value = [];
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

const progressChartOptions = computed(() => {
  return getGaugeChartOptions('Progress', goalDetails.value.progress || 0, 100);
});

const statusChartOptions = computed(() => {
  const statusData = [
    { name: 'Pending', value: 0 },
    { name: 'In Progress', value: 0 },
    { name: 'Completed', value: 0 },
    { name: 'Archived', value: 0 },
    { name: 'Closed', value: 0 },
  ];
  const currentStatus = goalDetails.value.status;
  const index = statusData.findIndex(item => item.name === currentStatus);
  if (index !== -1) {
    statusData[index].value = 1; // Mark the current status
  }
  return getPieChartOptions('Goal Status', statusData, 'name', 'value');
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