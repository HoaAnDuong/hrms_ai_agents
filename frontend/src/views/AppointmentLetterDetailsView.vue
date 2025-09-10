<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Appointment Letter Details (Add/Edit)</h2>
        <!-- Appointment Letter Form -->
        <div class="appointment-letter-form">
          <!-- Details Section -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-envelope-open-text"></i> Appointment Letter Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="job_applicant">Job Applicant</label>
                <select id="job_applicant" name="job_applicant" v-model="appointmentLetterDetails.job_applicant" class="shadow-border" @change="fetchJobApplicantDetails">
                  <option v-for="applicant in jobApplicantList" :key="applicant.name" :value="applicant.name">{{ applicant.applicant_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="applicant_name">Applicant Name (from Applicant)</label>
                <input type="text" id="applicant_name" name="applicant_name" v-model="appointmentLetterDetails.applicant_name" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="appointmentLetterDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="appointment_date">Appointment Date</label>
                <input type="date" id="appointment_date" name="appointment_date" v-model="appointmentLetterDetails.appointment_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="appointment_letter_template">Appointment Letter Template</label>
                <select id="appointment_letter_template" name="appointment_letter_template" v-model="appointmentLetterDetails.appointment_letter_template" class="shadow-border" @change="fetchTemplateContent">
                  <option v-for="template in appointmentLetterTemplateList" :key="template.name" :value="template.name">{{ template.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Body Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-file-alt"></i> Letter Body</h3>
            <div class="form-group full-width">
              <label for="introduction">Introduction</label>
              <textarea id="introduction" name="introduction" v-model="appointmentLetterDetails.introduction" class="shadow-border" rows="5"></textarea>
            </div>
            <div class="table-section shadow-border">
              <h4>Terms</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Title</th>
                    <th>Description</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!appointmentLetterDetails.terms || appointmentLetterDetails.terms.length === 0">
                    <td colspan="3" style="text-align: center;">No terms added.</td>
                  </tr>
                  <tr v-for="(term, index) in appointmentLetterDetails.terms" :key="term.name || index">
                    <td><input type="text" v-model="term.title" class="shadow-border"/></td>
                    <td><textarea v-model="term.description" class="shadow-border" rows="2"></textarea></td>
                    <td><button type="button" class="danger-small" @click="removeAppointmentLetterContent(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addAppointmentLetterContent"><i class="fa-solid fa-plus"></i> Add Term</button>
            </div>
            <div class="form-group full-width">
              <label for="closing_notes">Closing Notes</label>
              <textarea id="closing_notes" name="closing_notes" v-model="appointmentLetterDetails.closing_notes" class="shadow-border" rows="3"></textarea>
            </div>
          </div>

          <!-- Appointment Letter Overview Dashboard -->
          <div v-if="!isFetchingAppointmentLetterDetails && !appointmentLetterDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Appointment Letter Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="appointmentLetterCompanyChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="appointmentLetterTermsCountChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="appointmentLetterApplicantChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingAppointmentLetterDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading appointment letter overview...</p>
          </div>
          <div v-else-if="appointmentLetterDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading appointment letter overview: {{ appointmentLetterDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteAppointmentLetter" v-if="appointmentLetterName"><i class="fa-solid fa-trash"></i> Delete Appointment Letter</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveAppointmentLetter"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Job Offers</button>
        <button type="button" class="active">Appointment Letters</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="21" />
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

const appointmentLetterDetails = ref({
  name: '',
  job_applicant: '',
  applicant_name: '',
  company: '',
  appointment_date: null,
  appointment_letter_template: '',
  introduction: '',
  terms: [],
  closing_notes: '',
});

const route = useRoute();
const appointmentLetterName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: appointmentLetterData, error: appointmentLetterDetailsError, isFetching: isFetchingAppointmentLetterDetails, execute: fetchAppointmentLetterDetails } = useFrappeFetch(() => appointmentLetterName.value ? `/api/resource/Appointment Letter/${appointmentLetterName.value}?fields=["*","terms.*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'appointment letter details'),
});

const { data: jobApplicantListData, error: jobApplicantListError, isFetching: isFetchingJobApplicantList, execute: fetchJobApplicantList } = useFrappeFetch('/api/resource/Job Applicant?fields=["name","applicant_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job applicant list'),
});

const { data: companyListData, error: companyListError, isFetching: isFetchingCompanyList, execute: fetchCompanyList } = useFrappeFetch('/api/resource/Company?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'company list'),
});

const { data: appointmentLetterTemplateListData, error: appointmentLetterTemplateListError, isFetching: isFetchingAppointmentLetterTemplateList, execute: fetchAppointmentLetterTemplateList } = useFrappeFetch('/api/resource/Appointment Letter Template?fields=["name","introduction","terms.*"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'appointment letter template list'),
});

const jobApplicantList = ref([]);
const companyList = ref([]);
const appointmentLetterTemplateList = ref([]);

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

    if (appointmentLetterName.value) {
      // Existing document: fetch full details
      await fetchAppointmentLetterDetails();
      // The watch(appointmentLetterData) will handle merging fetched data into appointmentLetterDetails.value
    } else {
      // New document: reset to default empty state
      appointmentLetterDetails.value = {
        name: '',
        job_applicant: '',
        applicant_name: '',
        company: '',
        appointment_date: null,
        appointment_letter_template: '',
        introduction: '',
        terms: [],
        closing_notes: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          appointmentLetterDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Appointment Letter Details updated with query data:", appointmentLetterDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchJobApplicantList();
    await fetchCompanyList();
    await fetchAppointmentLetterTemplateList();
  } catch (error) {
    console.error("Error fetching data in AppointmentLetterDetailsView:", error);
  }
};

const fetchJobApplicantDetails = () => {
  if (appointmentLetterDetails.value.job_applicant) {
    const applicant = jobApplicantList.value.find(app => app.name === appointmentLetterDetails.value.job_applicant);
    if (applicant) {
      appointmentLetterDetails.value.applicant_name = applicant.applicant_name;
    }
  } else {
    appointmentLetterDetails.value.applicant_name = '';
  }
};

const fetchTemplateContent = () => {
  if (appointmentLetterDetails.value.appointment_letter_template) {
    const template = appointmentLetterTemplateList.value.find(temp => temp.name === appointmentLetterDetails.value.appointment_letter_template);
    if (template) {
      appointmentLetterDetails.value.introduction = template.introduction;
      appointmentLetterDetails.value.terms = template.terms ? template.terms.map(term => ({ ...term })) : []; // Deep copy
    }
  } else {
    appointmentLetterDetails.value.introduction = '';
    appointmentLetterDetails.value.terms = [];
  }
};

const addAppointmentLetterContent = () => {
  if (!appointmentLetterDetails.value.terms) {
    appointmentLetterDetails.value.terms = [];
  }
  appointmentLetterDetails.value.terms.push({
    title: '',
    description: '',
    doctype: 'Appointment Letter content',
    parentfield: 'terms',
    parenttype: 'Appointment Letter',
    idx: appointmentLetterDetails.value.terms.length + 1,
  });
};

const removeAppointmentLetterContent = (index) => {
  appointmentLetterDetails.value.terms.splice(index, 1);
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  appointmentLetterName.value = newName;
  fetchData();
});

watch(appointmentLetterData, (newData) => {
  if (newData) {
    // Merge newData into appointmentLetterDetails.value instead of overwriting
    Object.assign(appointmentLetterDetails.value, newData);
    fetchJobApplicantDetails(); // Update applicant name on load
    // No need to call fetchTemplateContent here as the data is already loaded from the API for existing records.
    console.log("Appointment Letter Details data updated from API:", appointmentLetterDetails.value);
  } else {
    console.log("Appointment Letter Details data from API is null or empty.");
    // Do not clear appointmentLetterDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(jobApplicantListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobApplicantList.value = newData;
    fetchJobApplicantDetails(); // Update if job applicant list loads after appointment letter data
  } else {
    jobApplicantList.value = [];
  }
}, { immediate: true });

watch(companyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    companyList.value = newData;
  } else {
    companyList.value = [];
  }
}, { immediate: true });

watch(appointmentLetterTemplateListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    appointmentLetterTemplateList.value = newData;
  } else {
    appointmentLetterTemplateList.value = [];
  }
}, { immediate: true });


const saveAppointmentLetter = async () => {
  if (!appointmentLetterDetails.value.job_applicant || !appointmentLetterDetails.value.company || !appointmentLetterDetails.value.appointment_date) {
    alert("Job Applicant, Company, and Appointment Date are required.");
    return;
  }

  try {
    const url = appointmentLetterName.value
      ? `/api/resource/Appointment Letter/${appointmentLetterName.value}`
      : `/api/resource/Appointment Letter`;
    const method = appointmentLetterName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(appointmentLetterDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, appointmentLetterDetails.value);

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
    console.log("Appointment Letter saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving appointment letter:", error);
    alert("Error saving appointment letter: " + error.message);
  }
};

const deleteAppointmentLetter = async () => {
  if (!confirm("Are you sure you want to delete this Appointment Letter?")) {
    return;
  }

  try {
    const url = `/api/resource/Appointment Letter/${appointmentLetterName.value}`;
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

    console.log("Appointment Letter deleted successfully.");
    router.push({ name: 'appointment-letter-list' });

  } catch (error) {
    console.error("Error deleting appointment letter:", error);
    alert("Error deleting appointment letter: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'appointment-letter-list' });
};

const appointmentLetterCompanyChartOptions = computed(() => {
  const data = {};
  if (appointmentLetterDetails.value.company) {
    data[appointmentLetterDetails.value.company] = (data[appointmentLetterDetails.value.company] || 0) + 1;
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + 1;
  }
  return getPieChartOptions(
    'Appointment Letter by Company',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const appointmentLetterTermsCountChartOptions = computed(() => {
  const count = appointmentLetterDetails.value.terms ? appointmentLetterDetails.value.terms.length : 0;
  const data = [
    { name: 'Number of Terms', value: count }
  ];

  return {
    title: {
      text: 'Number of Terms in Letter',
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
      data: ['Terms'],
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
        name: 'Number of Terms',
        type: 'bar',
        data: data.map(item => item.value),
        itemStyle: {
          color: '#91CC75'
        }
      }
    ]
  };
});

const appointmentLetterApplicantChartOptions = computed(() => {
  const data = {};
  if (appointmentLetterDetails.value.job_applicant) {
    data[appointmentLetterDetails.value.job_applicant] = (data[appointmentLetterDetails.value.job_applicant] || 0) + 1;
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + 1;
  }
  return getPieChartOptions(
    'Appointment Letter by Applicant',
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