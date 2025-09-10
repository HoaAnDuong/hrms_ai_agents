<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Job Requisition Details (Add/Edit)</h2>
        <!-- Job Requisition Form -->
        <div class="job-requisition-form">
          <!-- Job Requisition Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-file-invoice"></i> Job Requisition Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="naming_series">Naming Series</label>
                <input type="text" id="naming_series" name="naming_series" v-model="jobRequisitionDetails.naming_series" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation</label>
                <select id="designation" name="designation" v-model="jobRequisitionDetails.designation" class="shadow-border">
                  <option v-for="desig in designationList" :key="desig.name" :value="desig.name">{{ desig.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="department">Department</label>
                <select id="department" name="department" v-model="jobRequisitionDetails.department" class="shadow-border">
                  <option v-for="dept in departmentList" :key="dept.name" :value="dept.name">{{ dept.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="no_of_positions">No. of Positions</label>
                <input type="number" id="no_of_positions" name="no_of_positions" v-model.number="jobRequisitionDetails.no_of_positions" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="expected_compensation">Expected Compensation</label>
                <input type="number" id="expected_compensation" name="expected_compensation" v-model.number="jobRequisitionDetails.expected_compensation" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="jobRequisitionDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="status">Status</label>
                <select id="status" name="status" v-model="jobRequisitionDetails.status" class="shadow-border">
                  <option value="Pending">Pending</option>
                  <option value="Open & Approved">Open & Approved</option>
                  <option value="Rejected">Rejected</option>
                  <option value="Filled">Filled</option>
                  <option value="On Hold">On Hold</option>
                  <option value="Cancelled">Cancelled</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Requested By Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-user"></i> Requested By</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="requested_by">Requested By</label>
                <select id="requested_by" name="requested_by" v-model="jobRequisitionDetails.requested_by" class="shadow-border" @change="fetchEmployeeDetails">
                  <option v-for="emp in employeeList" :key="emp.name" :value="emp.name">{{ emp.employee_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="requested_by_name">Requested By (Name)</label>
                <input type="text" id="requested_by_name" name="requested_by_name" v-model="jobRequisitionDetails.requested_by_name" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="requested_by_dept">Requested By (Department)</label>
                <input type="text" id="requested_by_dept" name="requested_by_dept" v-model="jobRequisitionDetails.requested_by_dept" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="requested_by_designation">Requested By (Designation)</label>
                <input type="text" id="requested_by_designation" name="requested_by_designation" v-model="jobRequisitionDetails.requested_by_designation" class="shadow-border" readonly/>
              </div>
            </div>
          </div>

          <!-- Timelines Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-clock"></i> Timelines</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="posting_date">Posting Date</label>
                <input type="date" id="posting_date" name="posting_date" v-model="jobRequisitionDetails.posting_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="completed_on">Completed On</label>
                <input type="date" id="completed_on" name="completed_on" v-model="jobRequisitionDetails.completed_on" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="expected_by">Expected By</label>
                <input type="date" id="expected_by" name="expected_by" v-model="jobRequisitionDetails.expected_by" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="time_to_fill">Time to Fill (Days)</label>
                <input type="number" id="time_to_fill" name="time_to_fill" v-model.number="jobRequisitionDetails.time_to_fill" class="shadow-border"/>
              </div>
            </div>
          </div>

          <!-- Job Description Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-file-lines"></i> Job Description</h3>
            <div class="form-group full-width">
              <label for="description">Job Description</label>
              <textarea id="description" name="description" v-model="jobRequisitionDetails.description" class="shadow-border" rows="5" readonly></textarea>
            </div>
            <div class="form-group full-width">
              <label for="reason_for_requesting">Reason for Requesting</label>
              <textarea id="reason_for_requesting" name="reason_for_requesting" v-model="jobRequisitionDetails.reason_for_requesting" class="shadow-border" rows="3"></textarea>
            </div>
          </div>

          <!-- Job Requisition Overview Dashboard -->
          <div v-if="!isFetchingJobRequisitionDetails && !jobRequisitionDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Job Requisition Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="positionsByDesignationChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="jobRequisitionStatusChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="jobRequisitionDepartmentChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingJobRequisitionDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading job requisition overview...</p>
          </div>
          <div v-else-if="jobRequisitionDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading job requisition overview: {{ jobRequisitionDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteJobRequisition" v-if="jobRequisitionName"><i class="fa-solid fa-trash"></i> Delete Job Requisition</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveJobRequisition"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Staffing Plans</button>
        <button type="button" class="active">Job Requisitions</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="13" />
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

const jobRequisitionDetails = ref({
  name: '',
  naming_series: '',
  designation: '',
  department: '',
  no_of_positions: 0,
  expected_compensation: 0,
  company: '',
  status: 'Pending',
  requested_by: '',
  requested_by_name: '',
  requested_by_dept: '',
  requested_by_designation: '',
  posting_date: null,
  completed_on: null,
  expected_by: null,
  time_to_fill: 0,
  description: '',
  reason_for_requesting: '',
});

const route = useRoute();
const jobRequisitionName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: jobRequisitionData, error: jobRequisitionDetailsError, isFetching: isFetchingJobRequisitionDetails, execute: fetchJobRequisitionDetails } = useFrappeFetch(() => jobRequisitionName.value ? `/api/resource/Job Requisition/${jobRequisitionName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'job requisition details'),
});

const { data: designationListData, error: designationListError, isFetching: isFetchingDesignationList, execute: fetchDesignationList } = useFrappeFetch('/api/resource/Designation?fields=["name","description"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'designation list'),
});

const { data: departmentListData, error: departmentListError, isFetching: isFetchingDepartmentList, execute: fetchDepartmentList } = useFrappeFetch('/api/resource/Department?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'department list'),
});

const { data: companyListData, error: companyListError, isFetching: isFetchingCompanyList, execute: fetchCompanyList } = useFrappeFetch('/api/resource/Company?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'company list'),
});

const { data: employeeListData, error: employeeListError, isFetching: isFetchingEmployeeList, execute: fetchEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name","department","designation"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee list'),
});

const designationList = ref([]);
const departmentList = ref([]);
const companyList = ref([]);
const employeeList = ref([]);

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

    if (jobRequisitionName.value) {
      // Existing document: fetch full details
      await fetchJobRequisitionDetails();
      console.log("Job Requisition Details fetched:", jobRequisitionData.value);
    } else {
      // New document: reset to default empty state
      jobRequisitionDetails.value = {
        name: '',
        naming_series: '',
        designation: '',
        department: '',
        no_of_positions: 0,
        expected_compensation: 0,
        company: '',
        status: 'Pending',
        requested_by: '',
        requested_by_name: '',
        requested_by_dept: '',
        requested_by_designation: '',
        posting_date: null,
        completed_on: null,
        expected_by: null,
        time_to_fill: 0,
        description: '',
        reason_for_requesting: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          jobRequisitionDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Job Requisition Details updated with query data:", jobRequisitionDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchDesignationList();
    await fetchDepartmentList();
    await fetchCompanyList();
    await fetchEmployeeList();
  } catch (error) {
    console.error("Error fetching data in JobRequisitionDetailsView:", error);
  }
};

const fetchEmployeeDetails = async () => {
  if (jobRequisitionDetails.value.requested_by) {
    const employee = employeeList.value.find(emp => emp.name === jobRequisitionDetails.value.requested_by);
    if (employee) {
      jobRequisitionDetails.value.requested_by_name = employee.employee_name;
      jobRequisitionDetails.value.requested_by_dept = employee.department;
      jobRequisitionDetails.value.requested_by_designation = employee.designation;
    }
  } else {
    jobRequisitionDetails.value.requested_by_name = '';
    jobRequisitionDetails.value.requested_by_dept = '';
    jobRequisitionDetails.value.requested_by_designation = '';
  }
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  jobRequisitionName.value = newName;
  fetchData();
});

watch(jobRequisitionData, (newData) => {
  if (newData) {
    // Merge newData into jobRequisitionDetails.value instead of overwriting
    Object.assign(jobRequisitionDetails.value, newData);
    // Fetch description from designation if available
    if (jobRequisitionDetails.value.designation && designationList.value.length > 0) {
      const designation = designationList.value.find(d => d.name === jobRequisitionDetails.value.designation);
      if (designation) {
        jobRequisitionDetails.value.description = designation.description;
      }
    }
    console.log("Job Requisition Details data updated from API:", jobRequisitionDetails.value);
  } else {
    console.log("Job Requisition Details data from API is null or empty.");
    // Do not clear jobRequisitionDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(designationListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    designationList.value = newData;
    // Update description if designation is already set
    if (jobRequisitionDetails.value.designation) {
      const designation = designationList.value.find(d => d.name === jobRequisitionDetails.value.designation);
      if (designation) {
        jobRequisitionDetails.value.description = designation.description;
      }
    }
  } else {
    designationList.value = [];
  }
}, { immediate: true });

watch(departmentListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    departmentList.value = newData;
  } else {
    departmentList.value = [];
  }
}, { immediate: true });

watch(companyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    companyList.value = newData;
  } else {
    companyList.value = [];
  }
}, { immediate: true });

watch(employeeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeList.value = newData;
    fetchEmployeeDetails(); // Call this to populate requested_by_name etc. on load
  } else {
    employeeList.value = [];
  }
}, { immediate: true });


const saveJobRequisition = async () => {
  if (!jobRequisitionDetails.value.designation || !jobRequisitionDetails.value.department || !jobRequisitionDetails.value.no_of_positions || !jobRequisitionDetails.value.company || !jobRequisitionDetails.value.status) {
    alert("Designation, Department, No. of Positions, Company, and Status are required.");
    return;
  }

  try {
    const url = jobRequisitionName.value
      ? `/api/resource/Job Requisition/${jobRequisitionName.value}`
      : `/api/resource/Job Requisition`;
    const method = jobRequisitionName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(jobRequisitionDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, jobRequisitionDetails.value);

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
    console.log("Job Requisition saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving job requisition:", error);
    alert("Error saving job requisition: " + error.message);
  }
};

const deleteJobRequisition = async () => {
  if (!confirm("Are you sure you want to delete this Job Requisition?")) {
    return;
  }

  try {
    const url = `/api/resource/Job Requisition/${jobRequisitionName.value}`;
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

    console.log("Job Requisition deleted successfully.");
    router.push({ name: 'job-requisition-list' });

  } catch (error) {
    console.error("Error deleting job requisition:", error);
    alert("Error deleting job requisition: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'job-requisition-list' });
};

const positionsByDesignationChartOptions = computed(() => {
  const data = {};
  if (jobRequisitionDetails.value.designation) {
    data[jobRequisitionDetails.value.designation] = (data[jobRequisitionDetails.value.designation] || 0) + (jobRequisitionDetails.value.no_of_positions || 0);
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + (jobRequisitionDetails.value.no_of_positions || 0);
  }

  const designations = Object.keys(data).sort();
  const positions = designations.map(designation => data[designation]);

  return {
    title: {
      text: 'Number of Positions by Designation',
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
      name: 'Number of Positions'
    },
    series: [
      {
        name: 'Positions',
        type: 'bar',
        data: positions,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const jobRequisitionStatusChartOptions = computed(() => {
  const data = {};
  if (jobRequisitionDetails.value.status) {
    data[jobRequisitionDetails.value.status] = (data[jobRequisitionDetails.value.status] || 0) + 1;
  } else {
    data['Unknown'] = (data['Unknown'] || 0) + 1;
  }
  return getPieChartOptions(
    'Job Requisition Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const jobRequisitionDepartmentChartOptions = computed(() => {
  const data = {};
  if (jobRequisitionDetails.value.department) {
    data[jobRequisitionDetails.value.department] = (data[jobRequisitionDetails.value.department] || 0) + 1;
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + 1;
  }
  return getPieChartOptions(
    'Job Requisition by Department',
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