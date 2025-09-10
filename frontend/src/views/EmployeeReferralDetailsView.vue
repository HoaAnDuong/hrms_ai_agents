<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Employee Referral Details (Add/Edit)</h2>
        <!-- Employee Referral Form -->
        <div class="employee-referral-form">
          <!-- Details Section -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-user-plus"></i> Referral Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="first_name">First Name</label>
                <input type="text" id="first_name" name="first_name" v-model="employeeReferralDetails.first_name" class="shadow-border" @input="updateFullName"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="last_name">Last Name</label>
                <input type="text" id="last_name" name="last_name" v-model="employeeReferralDetails.last_name" class="shadow-border" @input="updateFullName"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="full_name">Full Name</label>
                <input type="text" id="full_name" name="full_name" v-model="employeeReferralDetails.full_name" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="date">Date</label>
                <input type="date" id="date" name="date" v-model="employeeReferralDetails.date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="status">Status</label>
                <select id="status" name="status" v-model="employeeReferralDetails.status" class="shadow-border">
                  <option value="Pending">Pending</option>
                  <option value="In Process">In Process</option>
                  <option value="Accepted">Accepted</option>
                  <option value="Rejected">Rejected</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="for_designation">For Designation</label>
                <select id="for_designation" name="for_designation" v-model="employeeReferralDetails.for_designation" class="shadow-border">
                  <option v-for="desig in designationList" :key="desig.name" :value="desig.name">{{ desig.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Referral Details Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-address-card"></i> Candidate Contact Details</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="email">Email</label>
                <input type="email" id="email" name="email" v-model="employeeReferralDetails.email" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="contact_no">Contact No.</label>
                <input type="text" id="contact_no" name="contact_no" v-model="employeeReferralDetails.contact_no" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="resume_link">Resume Link</label>
                <input type="url" id="resume_link" name="resume_link" v-model="employeeReferralDetails.resume_link" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="current_employer">Current Employer</label>
                <input type="text" id="current_employer" name="current_employer" v-model="employeeReferralDetails.current_employer" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="current_job_title">Current Job Title</label>
                <input type="text" id="current_job_title" name="current_job_title" v-model="employeeReferralDetails.current_job_title" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="resume">Resume Attachment</label>
                <input type="file" id="resume" name="resume" @change="handleResumeAttachment" class="shadow-border"/>
              </div>
            </div>
          </div>

          <!-- Referrer Details Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-user-tie"></i> Referrer Details</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="referrer">Referrer (Employee)</label>
                <select id="referrer" name="referrer" v-model="employeeReferralDetails.referrer" class="shadow-border" @change="fetchReferrerDetails">
                  <option v-for="emp in employeeList" :key="emp.name" :value="emp.name">{{ emp.employee_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="referrer_name">Referrer Name (from Employee)</label>
                <input type="text" id="referrer_name" name="referrer_name" v-model="employeeReferralDetails.referrer_name" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <input type="checkbox" id="is_applicable_for_referral_bonus" name="is_applicable_for_referral_bonus" v-model="employeeReferralDetails.is_applicable_for_referral_bonus"/>
                <label for="is_applicable_for_referral_bonus">Is Applicable for Referral Bonus</label>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="referral_payment_status">Referral Payment Status</label>
                <select id="referral_payment_status" name="referral_payment_status" v-model="employeeReferralDetails.referral_payment_status" class="shadow-border">
                  <option value="Unpaid">Unpaid</option>
                  <option value="Paid">Paid</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="department">Department (from Referrer Employee)</label>
                <input type="text" id="department" name="department" v-model="employeeReferralDetails.department" class="shadow-border" readonly/>
              </div>
            </div>
          </div>

          <!-- Additional Information Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-info-circle"></i> Additional Information</h3>
            <div class="form-group full-width">
              <label for="qualification_reason">Why is this Candidate Qualified for this Position?</label>
              <textarea id="qualification_reason" name="qualification_reason" v-model="employeeReferralDetails.qualification_reason" class="shadow-border" rows="5"></textarea>
            </div>
            <div class="form-group full-width">
              <label for="work_references">Work References</label>
              <textarea id="work_references" name="work_references" v-model="employeeReferralDetails.work_references" class="shadow-border" rows="5"></textarea>
            </div>
          </div>

          <!-- Employee Referral Overview Dashboard -->
          <div v-if="!isFetchingEmployeeReferralDetails && !employeeReferralDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Employee Referral Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="referralStatusChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="referralBonusStatusChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="referralDesignationChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingEmployeeReferralDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading employee referral overview...</p>
          </div>
          <div v-else-if="employeeReferralDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading employee referral overview: {{ employeeReferralDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteEmployeeReferral" v-if="employeeReferralName"><i class="fa-solid fa-trash"></i> Delete Employee Referral</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveEmployeeReferral"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Appointment Letters</button>
        <button type="button" class="active">Employee Referrals</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="22" />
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

const employeeReferralDetails = ref({
  name: '',
  first_name: '',
  last_name: '',
  full_name: '',
  date: null,
  status: 'Pending',
  for_designation: '',
  email: '',
  contact_no: '',
  resume_link: '',
  current_employer: '',
  current_job_title: '',
  resume: null,
  referrer: '',
  referrer_name: '',
  is_applicable_for_referral_bonus: 0,
  referral_payment_status: 'Unpaid',
  department: '',
  qualification_reason: '',
  work_references: '',
  amended_from: '',
});

const route = useRoute();
const employeeReferralName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: employeeReferralData, error: employeeReferralDetailsError, isFetching: isFetchingEmployeeReferralDetails, execute: fetchEmployeeReferralDetails } = useFrappeFetch(() => employeeReferralName.value ? `/api/resource/Employee Referral/${employeeReferralName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'employee referral details'),
});

const { data: designationListData, error: designationListError, isFetching: isFetchingDesignationList, execute: fetchDesignationList } = useFrappeFetch('/api/resource/Designation?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'designation list'),
});

const { data: employeeListData, error: employeeListError, isFetching: isFetchingEmployeeList, execute: fetchEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name","department"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee list'),
});

const { data: employeeReferralListForAmendedFromData, error: employeeReferralListForAmendedFromError, isFetching: isFetchingEmployeeReferralListForAmendedFrom, execute: fetchEmployeeReferralListForAmendedFrom } = useFrappeFetch('/api/resource/Employee Referral?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee referral list for amended from'),
});

const designationList = ref([]);
const employeeList = ref([]);
const employeeReferralList = ref([]);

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

    if (employeeReferralName.value) {
      // Existing document: fetch full details
      await fetchEmployeeReferralDetails();
      console.log("Employee Referral Details fetched:", employeeReferralData.value);
    } else {
      // New document: reset to default empty state
      employeeReferralDetails.value = {
        name: '',
        first_name: '',
        last_name: '',
        full_name: '',
        date: null,
        status: 'Pending',
        for_designation: '',
        email: '',
        contact_no: '',
        resume_link: '',
        current_employer: '',
        current_job_title: '',
        resume: null,
        referrer: '',
        referrer_name: '',
        is_applicable_for_referral_bonus: 0,
        referral_payment_status: 'Unpaid',
        department: '',
        qualification_reason: '',
        work_references: '',
        amended_from: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          employeeReferralDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Employee Referral Details updated with query data:", employeeReferralDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchDesignationList();
    await fetchEmployeeList();
    await fetchEmployeeReferralListForAmendedFrom();
  } catch (error) {
    console.error("Error fetching data in EmployeeReferralDetailsView:", error);
  }
};

const updateFullName = () => {
  employeeReferralDetails.value.full_name = `${employeeReferralDetails.value.first_name || ''} ${employeeReferralDetails.value.last_name || ''}`.trim();
};

const handleResumeAttachment = (event) => {
  employeeReferralDetails.value.resume = event.target.files[0];
};

const fetchReferrerDetails = () => {
  if (employeeReferralDetails.value.referrer) {
    const referrer = employeeList.value.find(emp => emp.name === employeeReferralDetails.value.referrer);
    if (referrer) {
      employeeReferralDetails.value.referrer_name = referrer.employee_name;
      employeeReferralDetails.value.department = referrer.department;
    }
  } else {
    employeeReferralDetails.value.referrer_name = '';
    employeeReferralDetails.value.department = '';
  }
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  employeeReferralName.value = newName;
  fetchData();
});

watch(employeeReferralData, (newData) => {
  if (newData) {
    // Merge newData into employeeReferralDetails.value instead of overwriting
    Object.assign(employeeReferralDetails.value, newData);
    fetchReferrerDetails(); // Update referrer details on load
    console.log("Employee Referral Details data updated from API:", employeeReferralDetails.value);
  } else {
    console.log("Employee Referral Details data from API is null or empty.");
    // Do not clear employeeReferralDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(designationListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    designationList.value = newData;
  } else {
    designationList.value = [];
  }
}, { immediate: true });

watch(employeeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeList.value = newData;
    fetchReferrerDetails(); // Update if employee list loads after referral data
  } else {
    employeeList.value = [];
  }
}, { immediate: true });

watch(employeeReferralListForAmendedFromData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeReferralList.value = newData;
  } else {
    employeeReferralList.value = [];
  }
}, { immediate: true });


const saveEmployeeReferral = async () => {
  if (!employeeReferralDetails.value.first_name || !employeeReferralDetails.value.last_name || !employeeReferralDetails.value.date || !employeeReferralDetails.value.status || !employeeReferralDetails.value.for_designation || !employeeReferralDetails.value.email || !employeeReferralDetails.value.referrer) {
    alert("First Name, Last Name, Date, Status, For Designation, Email, and Referrer are required.");
    return;
  }

  try {
    const url = employeeReferralName.value
      ? `/api/resource/Employee Referral/${employeeReferralName.value}`
      : `/api/resource/Employee Referral`;
    const method = employeeReferralName.value ? 'PUT' : 'POST';
    
    const formData = new FormData();
    for (const key in employeeReferralDetails.value) {
      if (key === 'resume' && employeeReferralDetails.value[key]) {
        formData.append(key, employeeReferralDetails.value[key]);
      } else if (key !== 'resume') {
        formData.append(key, employeeReferralDetails.value[key]);
      }
    }

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with form data:`, employeeReferralDetails.value);

    const response = await fetch(url, {
      method: method,
      headers: headers,
      body: formData,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log("Employee Referral saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving employee referral:", error);
    alert("Error saving employee referral: " + error.message);
  }
};

const deleteEmployeeReferral = async () => {
  if (!confirm("Are you sure you want to delete this Employee Referral?")) {
    return;
  }

  try {
    const url = `/api/resource/Employee Referral/${employeeReferralName.value}`;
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

    console.log("Employee Referral deleted successfully.");
    router.push({ name: 'employee-referral-list' });

  } catch (error) {
    console.error("Error deleting employee referral:", error);
    alert("Error deleting employee referral: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'employee-referral-list' });
};

const referralStatusChartOptions = computed(() => {
  const data = {};
  if (employeeReferralDetails.value.status) {
    data[employeeReferralDetails.value.status] = (data[employeeReferralDetails.value.status] || 0) + 1;
  } else {
    data['Unknown'] = (data['Unknown'] || 0) + 1;
  }
  return getPieChartOptions(
    'Referral Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const referralBonusStatusChartOptions = computed(() => {
  const data = {};
  if (employeeReferralDetails.value.is_applicable_for_referral_bonus) {
    data[employeeReferralDetails.value.referral_payment_status || 'Unpaid'] = (data[employeeReferralDetails.value.referral_payment_status || 'Unpaid'] || 0) + 1;
  } else {
    data['Not Applicable'] = (data['Not Applicable'] || 0) + 1;
  }
  return getPieChartOptions(
    'Referral Bonus Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const referralDesignationChartOptions = computed(() => {
  const data = {};
  if (employeeReferralDetails.value.for_designation) {
    data[employeeReferralDetails.value.for_designation] = (data[employeeReferralDetails.value.for_designation] || 0) + 1;
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + 1;
  }
  return getPieChartOptions(
    'Referral by Designation',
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