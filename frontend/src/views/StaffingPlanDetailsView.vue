<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Staffing Plan Details (Add/Edit)</h2>
        <!-- Staffing Plan Form -->
        <div class="staffing-plan-form">
          <!-- Staffing Plan Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-clipboard-list"></i> Staffing Plan Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="staffingPlanDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="department">Department</label>
                <select id="department" name="department" v-model="staffingPlanDetails.department" class="shadow-border">
                  <option v-for="dept in departmentList" :key="dept.name" :value="dept.name">{{ dept.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="from_date">From Date</label>
                <input type="date" id="from_date" name="from_date" v-model="staffingPlanDetails.from_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="to_date">To Date</label>
                <input type="date" id="to_date" name="to_date" v-model="staffingPlanDetails.to_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="total_estimated_budget">Total Estimated Budget</label>
                <input type="number" id="total_estimated_budget" name="total_estimated_budget" v-model="staffingPlanDetails.total_estimated_budget" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="amended_from">Amended From</label>
                <select id="amended_from" name="amended_from" v-model="staffingPlanDetails.amended_from" class="shadow-border">
                  <option v-for="plan in staffingPlanList" :key="plan.name" :value="plan.name">{{ plan.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Staffing Plan Details Table -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-table"></i> Staffing Plan Details</h3>
            <button type="button" class="button primary small-button" @click="addStaffingPlanDetail"><i class="fa-solid fa-plus"></i> Add Detail</button>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th>Designation</th>
                  <th>Vacancies</th>
                  <th>Estimated Cost Per Position</th>
                  <th>Total Estimated Cost</th>
                  <th>Current Count</th>
                  <th>Current Openings</th>
                  <th>Number of Positions</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(detail, index) in staffingPlanDetails.staffing_plan_details" :key="index">
                  <td>
                    <select v-model="detail.designation" class="shadow-border">
                      <option v-for="desig in designationList" :key="desig.name" :value="desig.name">{{ desig.name }}</option>
                    </select>
                  </td>
                  <td><input type="number" v-model.number="detail.vacancies" @input="calculateTotalEstimatedCost(detail)" class="shadow-border"/></td>
                  <td><input type="number" v-model.number="detail.estimated_cost_per_position" @input="calculateTotalEstimatedCost(detail)" class="shadow-border"/></td>
                  <td><input type="number" v-model.number="detail.total_estimated_cost" class="shadow-border" readonly/></td>
                  <td><input type="number" v-model.number="detail.current_count" class="shadow-border"/></td>
                  <td><input type="number" v-model.number="detail.current_openings" class="shadow-border"/></td>
                  <td><input type="number" v-model.number="detail.number_of_positions" class="shadow-border"/></td>
                  <td class="actions">
                    <a href="#" title="Remove" class="delete" @click.prevent="removeStaffingPlanDetail(index)"><i class="fa-solid fa-trash"></i></a>
                  </td>
                </tr>
                <tr v-if="!staffingPlanDetails.staffing_plan_details || staffingPlanDetails.staffing_plan_details.length === 0">
                  <td colspan="8" style="text-align: center;">No staffing plan details added.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Staffing Plan Overview Dashboard -->
          <div v-if="!isFetchingStaffingPlanDetails && !staffingPlanDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Staffing Plan Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="totalEstimatedBudgetChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="vacanciesByDesignationChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="staffingPlanDetailsByDepartmentChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingStaffingPlanDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading staffing plan overview...</p>
          </div>
          <div v-else-if="staffingPlanDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading staffing plan overview: {{ staffingPlanDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteStaffingPlan" v-if="staffingPlanName"><i class="fa-solid fa-trash"></i> Delete Staffing Plan</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveStaffingPlan"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button" class="active">Staffing Plans</button>
        <button type="button">Job Requisitions</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="12" />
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

const staffingPlanDetails = ref({
  name: '',
  company: '',
  department: '',
  from_date: null,
  to_date: null,
  staffing_plan_details: [],
  total_estimated_budget: 0,
  amended_from: '',
});

const route = useRoute();
const staffingPlanName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: staffingPlanData, error: staffingPlanDetailsError, isFetching: isFetchingStaffingPlanDetails, execute: fetchStaffingPlanDetails } = useFrappeFetch(() => staffingPlanName.value ? `/api/resource/Staffing Plan/${staffingPlanName.value}?fields=["*","staffing_plan_details.*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'staffing plan details'),
});

const { data: companyListData, error: companyListError, isFetching: isFetchingCompanyList, execute: fetchCompanyList } = useFrappeFetch('/api/resource/Company?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'company list'),
});

const { data: departmentListData, error: departmentListError, isFetching: isFetchingDepartmentList, execute: fetchDepartmentList } = useFrappeFetch('/api/resource/Department?fields=["name"]&limit_page_length=1000', {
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

const { data: staffingPlanListData, error: staffingPlanListError, isFetching: isFetchingStaffingPlanList, execute: fetchStaffingPlanList } = useFrappeFetch('/api/resource/Staffing Plan?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'staffing plan list'),
});

const companyList = ref([]);
const departmentList = ref([]);
const designationList = ref([]);
const staffingPlanList = ref([]);

const fetchData = async () => {
  try {
    if (staffingPlanName.value) {
      await fetchStaffingPlanDetails();
      console.log("Staffing Plan Details fetched:", staffingPlanData.value);
    } else {
      // Reset staffingPlanDetails for new creation
      staffingPlanDetails.value = {
        name: '',
        company: '',
        department: '',
        from_date: null,
        to_date: null,
        staffing_plan_details: [],
        total_estimated_budget: 0,
        amended_from: '',
      };
    }
    await fetchCompanyList();
    await fetchDepartmentList();
    await fetchDesignationList();
    await fetchStaffingPlanList();
  } catch (error) {
    console.error("Error fetching data in StaffingPlanDetailsView:", error);
  }
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  staffingPlanName.value = newName;
  fetchData();
});

watch(staffingPlanData, (newData) => {
  if (newData) {
    staffingPlanDetails.value = newData;
    console.log("Staffing Plan Details data updated:", staffingPlanDetails.value);
  } else {
    console.log("Staffing Plan Details data is null or empty.");
  }
}, { immediate: true });

watch(companyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    companyList.value = newData;
  } else {
    companyList.value = [];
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

watch(staffingPlanListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    staffingPlanList.value = newData;
  } else {
    staffingPlanList.value = [];
  }
}, { immediate: true });

const calculateTotalEstimatedCost = (detail) => {
  detail.total_estimated_cost = (detail.vacancies || 0) * (detail.estimated_cost_per_position || 0);
  updateOverallTotalEstimatedBudget();
};

const updateOverallTotalEstimatedBudget = () => {
  staffingPlanDetails.value.total_estimated_budget = staffingPlanDetails.value.staffing_plan_details.reduce((sum, detail) => sum + (detail.total_estimated_cost || 0), 0);
};

const addStaffingPlanDetail = () => {
  staffingPlanDetails.value.staffing_plan_details.push({
    designation: '',
    vacancies: 0,
    estimated_cost_per_position: 0,
    total_estimated_cost: 0,
    current_count: 0,
    current_openings: 0,
    number_of_positions: 0,
  });
};

const removeStaffingPlanDetail = (index) => {
  staffingPlanDetails.value.staffing_plan_details.splice(index, 1);
  updateOverallTotalEstimatedBudget();
};

const saveStaffingPlan = async () => {
  if (!staffingPlanDetails.value.company || !staffingPlanDetails.value.department || !staffingPlanDetails.value.from_date || !staffingPlanDetails.value.to_date) {
    alert("Company, Department, From Date, and To Date are required.");
    return;
  }

  try {
    const url = staffingPlanName.value
      ? `/api/resource/Staffing Plan/${staffingPlanName.value}`
      : `/api/resource/Staffing Plan`;
    const method = staffingPlanName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(staffingPlanDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, staffingPlanDetails.value);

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
    console.log("Staffing Plan saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving staffing plan:", error);
    alert("Error saving staffing plan: " + error.message);
  }
};

const deleteStaffingPlan = async () => {
  if (!confirm("Are you sure you want to delete this Staffing Plan?")) {
    return;
  }

  try {
    const url = `/api/resource/Staffing Plan/${staffingPlanName.value}`;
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

    console.log("Staffing Plan deleted successfully.");
    router.push({ name: 'staffing-plan-list' });

  } catch (error) {
    console.error("Error deleting staffing plan:", error);
    alert("Error deleting staffing plan: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'staffing-plan-list' });
};

const totalEstimatedBudgetChartOptions = computed(() => {
  const data = {};
  if (staffingPlanDetails.value.staffing_plan_details) {
    staffingPlanDetails.value.staffing_plan_details.forEach(detail => {
      const designation = detail.designation || 'Unassigned';
      data[designation] = (data[designation] || 0) + (detail.total_estimated_cost || 0);
    });
  }

  const designations = Object.keys(data).sort();
  const budgets = designations.map(designation => data[designation]);

  return {
    title: {
      text: 'Total Estimated Budget by Designation',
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
      data: designations,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Estimated Budget'
    },
    series: [
      {
        name: 'Estimated Budget',
        type: 'bar',
        data: budgets,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const vacanciesByDesignationChartOptions = computed(() => {
  const data = {};
  if (staffingPlanDetails.value.staffing_plan_details) {
    staffingPlanDetails.value.staffing_plan_details.forEach(detail => {
      const designation = detail.designation || 'Unassigned';
      data[designation] = (data[designation] || 0) + (detail.vacancies || 0);
    });
  }
  return getPieChartOptions(
    'Vacancies by Designation',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const staffingPlanDetailsByDepartmentChartOptions = computed(() => {
  const data = {};
  if (staffingPlanDetails.value.department) {
    data[staffingPlanDetails.value.department] = (data[staffingPlanDetails.value.department] || 0) + 1;
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + 1;
  }
  return getPieChartOptions(
    'Staffing Plan by Department',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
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