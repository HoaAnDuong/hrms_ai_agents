<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i22tyof" class="middle-content"> <!-- Scroll wrapper -->
        <h1><i class="fa-solid fa-search"></i> CV Screening</h1>
        <h2><i class="fa-solid fa-user-check"></i> Applicant Details & Screening</h2>
        <p id="i4nrumb">Job Opening: <a href="#">{{ jobApplicantDetails.job_title || 'N/A' }}</a></p>

        <!-- Applicant Information Section -->
        <div class="form-section shadow-border">
          <h3><i class="fa-solid fa-user"></i> Applicant Information</h3>
          <div class="form-grid">
            <div class="form-group">
              <label for="applicant_name">Applicant Name</label>
              <input type="text" id="applicant_name" v-model="jobApplicantDetails.applicant_name" required class="shadow-border"/>
            </div>
            <div class="form-group">
              <label for="email_id">Email Address</label>
              <input type="email" id="email_id" v-model="jobApplicantDetails.email_id" required class="shadow-border"/>
            </div>
            <div class="form-group">
              <label for="phone_number">Phone Number</label>
              <input type="tel" id="phone_number" v-model="jobApplicantDetails.phone_number" class="shadow-border"/>
            </div>
            <div class="form-group">
              <label for="country">Country</label>
              <select id="country" v-model="jobApplicantDetails.country" class="shadow-border">
                <option value="">Select Country</option>
                <option v-for="country in countryList" :key="country.name" :value="country.name">{{ country.name }}</option>
              </select>
            </div>
            <div class="form-group">
              <label for="job_title">Job Opening</label>
              <select id="job_title" v-model="jobApplicantDetails.job_title" @change="fetchJobOpeningDesignation" class="shadow-border">
                <option value="">Select Job Opening</option>
                <option v-for="job in jobOpeningList" :key="job.name" :value="job.name">{{ job.job_title }}</option>
              </select>
            </div>
            <div class="form-group">
              <label for="designation">Designation</label>
              <input type="text" id="designation" v-model="jobApplicantDetails.designation" readonly class="shadow-border"/>
            </div>
          </div>
        </div>

        <!-- Source and Status Section -->
        <div class="form-section shadow-border">
          <h3><i class="fa-solid fa-info-circle"></i> Source and Status</h3>
          <div class="form-grid">
            <div class="form-group">
              <label for="status">Status</label>
              <select id="status" class="shadow-border" v-model="jobApplicantDetails.status">
                <option value="Open">Open</option>
                <option value="Replied">Replied</option>
                <option value="Rejected">Rejected</option>
                <option value="Hold">Hold</option>
                <option value="Accepted">Accepted</option>
              </select>
            </div>
            <div class="form-group">
              <label for="source">Source</label>
              <select id="source" v-model="jobApplicantDetails.source" class="shadow-border">
                <option value="">Select Source</option>
                <option v-for="source in jobApplicantSourceList" :key="source.name" :value="source.name">{{ source.name }}</option>
              </select>
            </div>
            <div class="form-group" v-if="jobApplicantDetails.source === 'Employee Referral'">
              <label for="source_name">Source Name (Employee)</label>
              <select id="source_name" v-model="jobApplicantDetails.source_name" class="shadow-border">
                <option value="">Select Employee</option>
                <option v-for="employee in employeeList" :key="employee.name" :value="employee.name">{{ employee.employee_name }}</option>
              </select>
            </div>
            <div class="form-group" v-if="jobApplicantDetails.source === 'Employee Referral'">
              <label for="employee_referral">Employee Referral (Read-only)</label>
              <input type="text" id="employee_referral" v-model="jobApplicantDetails.employee_referral" readonly class="shadow-border"/>
            </div>
            <div class="form-group">
              <label for="applicant_rating">Applicant Rating</label>
              <input type="number" id="applicant_rating" placeholder="Enter score or rating" v-model.number="jobApplicantDetails.applicant_rating" min="1" max="5" class="shadow-border"/>
            </div>
          </div>
        </div>

        <div class="form-view-container">
          <!-- Left Part - CV Viewer Area -->
          <div id="iije24f" class="cv-viewer-area shadow-border">
            <h3><i class="fa-solid fa-file-pdf"></i> CV: {{ jobApplicantDetails.applicant_name || 'Applicant' }}</h3>
            <div class="form-grid">
              <div class="form-group gjs-grid-column">
                <label for="resume_attachment">Resume Attachment</label>
                <input type="file" id="resume_attachment" name="resume_attachment" @change="handleResumeAttachment" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="resume_link">Resume Link</label>
                <input type="url" id="resume_link" name="resume_link" v-model="jobApplicantDetails.resume_link" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="notes">Notes</label>
                <textarea id="notes" placeholder="Enter comments, personal evaluation..." class="shadow-border" v-model="jobApplicantDetails.notes"></textarea>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="cover_letter">Cover Letter</label>
                <textarea id="cover_letter" placeholder="Enter cover letter content..." class="shadow-border" v-model="jobApplicantDetails.cover_letter"></textarea>
              </div>
            </div>
            <div id="iex4f3h" class="cv-viewer-placeholder">
              <template v-if="cvPreviewUrl">
                <iframe :src="cvPreviewUrl" width="100%" height="500px" frameborder="0"></iframe>
              </template>
              <template v-else>
                CV Viewer Placeholder<br/>
                (Displays PDF/DOCX content or `Job Applicant` Form data)
                <br/><br/><em>(Viewer toolbar: Zoom, Download, etc.)</em>
              </template>
            </div>
          </div>
          <!-- Right Part - Screening Details Area -->
          <div id="iuk9bjf" class="screening-details-area shadow-border">
            <h3><i class="fa-solid fa-tasks"></i> Screening Information</h3>
            <!-- Manual Screening Section -->
            <div class="manual-screening-section">
              <h4><i class="fa-solid fa-user-edit"></i> Manual Evaluation</h4>
              <div id="imxrsuv" class="form-actions">
                <button type="button" class="primary" @click="saveJobApplicant"><i class="fa-solid fa-save"></i> Save Changes</button>
              </div>
            </div>
            <!-- Action Buttons for Applicant -->
            <div class="screening-actions">
              <button type="button" id="i50g0za" class="secondary"><i class="fa-solid fa-envelope"></i> Send Rejection Email</button>
              <button type="button" id="ihxe1qt" class="success"><i class="fa-solid fa-calendar-plus"></i> Schedule Interview</button>
              <button type="button" class="danger" @click="deleteJobApplicant" v-if="jobApplicantName"><i class="fa-solid fa-trash"></i> Delete Applicant</button>
              <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
              <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
            </div>
          </div>
        </div>

        <!-- Salary Expectation Section -->
        <div class="form-section shadow-border">
          <h3><i class="fa-solid fa-money-bill-wave"></i> Salary Expectation</h3>
          <div class="form-grid">
            <div class="form-group">
              <label for="currency">Currency</label>
              <select id="currency" v-model="jobApplicantDetails.currency" class="shadow-border">
                <option value="">Select Currency</option>
                <option v-for="currency in currencyList" :key="currency.name" :value="currency.name">{{ currency.name }}</option>
              </select>
            </div>
            <div class="form-group">
              <label for="lower_range">Lower Range</label>
              <input type="number" id="lower_range" v-model.number="jobApplicantDetails.lower_range" class="shadow-border"/>
            </div>
            <div class="form-group">
              <label for="upper_range">Upper Range</label>
              <input type="number" id="upper_range" v-model.number="jobApplicantDetails.upper_range" class="shadow-border"/>
            </div>
          </div>
        </div>

        <!-- Job Applicant Overview Dashboard -->
        <div v-if="!isFetchingJobApplicantDetails && !jobApplicantDetailsError" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Job Applicant Overview</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="applicantStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="applicantRatingChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="salaryExpectationChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingJobApplicantDetails" class="form-section shadow-border">
          <p style="text-align: center;">Loading job applicant overview...</p>
        </div>
        <div v-else-if="jobApplicantDetailsError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading job applicant overview: {{ jobApplicantDetailsError.message }}</p>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Job Openings</button>
        <button type="button" class="active">Job Applicants</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="15" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch, FileUploadHandler } from "frappe-ui";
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

const jobApplicantDetails = ref({
  name: '',
  applicant_name: '',
  email_id: '',
  phone_number: '',
  country: '',
  job_title: '',
  designation: '',
  status: 'Open',
  source: '',
  source_name: '',
  employee_referral: '',
  applicant_rating: 0,
  notes: '',
  cover_letter: '',
  resume_attachment: '', // Changed to empty string to store URL
  resume_link: '',
  currency: '',
  lower_range: 0,
  upper_range: 0,
});

const route = useRoute();
const jobApplicantName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: jobApplicantData, error: jobApplicantDetailsError, isFetching: isFetchingJobApplicantDetails, execute: fetchJobApplicantDetails } = useFrappeFetch(() => jobApplicantName.value ? `/api/resource/Job Applicant/${jobApplicantName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'job applicant details'),
});

const { data: countryListData, error: countryListError, isFetching: isFetchingCountryList, execute: fetchCountryList } = useFrappeFetch('/api/resource/Country?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'country list'),
});

const { data: jobOpeningListData, error: jobOpeningListError, isFetching: isFetchingJobOpeningList, execute: fetchJobOpeningList } = useFrappeFetch('/api/resource/Job Opening?fields=["name","job_title","designation"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job opening list'),
});

const { data: jobApplicantSourceListData, error: jobApplicantSourceListError, isFetching: isFetchingJobApplicantSourceList, execute: fetchJobApplicantSourceList } = useFrappeFetch('/api/resource/Job Applicant Source?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job applicant source list'),
});

const { data: employeeListData, error: employeeListError, isFetching: isFetchingEmployeeList, execute: fetchEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee list'),
});

const { data: employeeReferralListData, error: employeeReferralListError, isFetching: isFetchingEmployeeReferralList, execute: fetchEmployeeReferralList } = useFrappeFetch('/api/resource/Employee Referral?fields=["name","full_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee referral list'),
});

const { data: currencyListData, error: currencyListError, isFetching: isFetchingCurrencyList, execute: fetchCurrencyList } = useFrappeFetch('/api/resource/Currency?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'currency list'),
});

const countryList = ref([]);
const jobOpeningList = ref([]);
const jobApplicantSourceList = ref([]);
const employeeList = ref([]);
const employeeReferralList = ref([]);
const currencyList = ref([]);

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

    if (jobApplicantName.value) {
      // Existing document: fetch full details
      await fetchJobApplicantDetails();
      // The watch(jobApplicantData) will handle merging fetched data into jobApplicantDetails.value
    } else {
      // New document: reset to default empty state
      jobApplicantDetails.value = {
        name: '',
        applicant_name: '',
        email_id: '',
        phone_number: '',
        country: '',
        job_title: '',
        designation: '',
        status: 'Open',
        source: '',
        source_name: '',
        employee_referral: '',
        applicant_rating: 0,
        notes: '',
        cover_letter: '',
        resume_attachment: null,
        resume_link: '',
        currency: '',
        lower_range: 0,
        upper_range: 0,
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          jobApplicantDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Job Applicant Details updated with query data:", jobApplicantDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchCountryList();
    await fetchJobOpeningList();
    await fetchJobApplicantSourceList();
    await fetchEmployeeList();
    await fetchEmployeeReferralList();
    await fetchCurrencyList();
  } catch (error) {
    console.error("Error fetching data in JobApplicantDetailsView:", error);
  }
};

const fetchJobOpeningDesignation = () => {
  if (jobApplicantDetails.value.job_title) {
    const jobOpening = jobOpeningList.value.find(job => job.name === jobApplicantDetails.value.job_title);
    if (jobOpening) {
      jobApplicantDetails.value.designation = jobOpening.designation;
    }
  } else {
    jobApplicantDetails.value.designation = '';
  }
};

const handleResumeAttachment = async (event) => {
  const file = event.target.files[0];
  if (file) {
    const fileUploadHandler = new FileUploadHandler();
    try {
      const result = await fileUploadHandler.upload(file, {
        private: true // Assuming private files are desired, similar to ChatHistorySection
      });
      console.log("Resume uploaded successfully:", result);
      jobApplicantDetails.value.resume_attachment = result.file_url; // Store the file URL
    } catch (error) {
      console.error("Error uploading resume:", error);
      alert("Error uploading resume: " + error.message);
      jobApplicantDetails.value.resume_attachment = ''; // Clear on error
    }
  }
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  jobApplicantName.value = newName;
  fetchData();
});

watch(jobApplicantData, (newData) => {
  if (newData) {
    // Merge newData into jobApplicantDetails.value instead of overwriting
    Object.assign(jobApplicantDetails.value, newData);
    fetchJobOpeningDesignation(); // Update designation on load if job title is set
    console.log("Job Applicant Details data updated from API:", jobApplicantDetails.value);
  } else {
    console.log("Job Applicant Details data from API is null or empty.");
    // Do not clear jobApplicantDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(countryListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    countryList.value = newData;
  } else {
    countryList.value = [];
  }
}, { immediate: true });

watch(jobOpeningListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobOpeningList.value = newData;
    fetchJobOpeningDesignation(); // Update designation if job opening list loads after job applicant data
  } else {
    jobOpeningList.value = [];
  }
}, { immediate: true });

watch(jobApplicantSourceListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobApplicantSourceList.value = newData;
  } else {
    jobApplicantSourceList.value = [];
  }
}, { immediate: true });

watch(employeeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeList.value = newData;
  } else {
    employeeList.value = [];
  }
}, { immediate: true });

watch(employeeReferralListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeReferralList.value = newData;
  } else {
    employeeReferralList.value = [];
  }
}, { immediate: true });

watch(currencyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    currencyList.value = newData;
  } else {
    currencyList.value = [];
  }
}, { immediate: true });


const saveJobApplicant = async () => {
  if (!jobApplicantDetails.value.applicant_name || !jobApplicantDetails.value.email_id || !jobApplicantDetails.value.job_title || !jobApplicantDetails.value.status) {
    alert("Applicant Name, Email ID, Job Title, and Status are required.");
    return;
  }

  try {
    const url = jobApplicantName.value
      ? `/api/resource/Job Applicant/${jobApplicantName.value}`
      : `/api/resource/Job Applicant`;
    const method = jobApplicantName.value ? 'PUT' : 'POST';
    
    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json', // Ensure Content-Type is set for JSON body
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with data:`, jobApplicantDetails.value);

    const response = await fetch(url, {
      method: method,
      headers: headers,
      body: JSON.stringify(jobApplicantDetails.value), // Send as JSON
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log("Job Applicant saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving job applicant:", error);
    alert("Error saving job applicant: " + error.message);
  }
};

const deleteJobApplicant = async () => {
  if (!confirm("Are you sure you want to delete this Job Applicant?")) {
    return;
  }

  try {
    const url = `/api/resource/Job Applicant/${jobApplicantName.value}`;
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

    console.log("Job Applicant deleted successfully.");
    router.push({ name: 'job-applicant-list' });

  } catch (error) {
    console.error("Error deleting job applicant:", error);
    alert("Error deleting job applicant: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'job-applicant-list' });
};

const applicantStatusChartOptions = computed(() => {
  const data = {};
  if (jobApplicantDetails.value.status) {
    data[jobApplicantDetails.value.status] = (data[jobApplicantDetails.value.status] || 0) + 1;
  } else {
    data['Unknown'] = (data['Unknown'] || 0) + 1;
  }
  return getPieChartOptions(
    'Applicant Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const applicantRatingChartOptions = computed(() => {
  const data = {};
  if (jobApplicantDetails.value.applicant_rating) {
    data[`Rating ${jobApplicantDetails.value.applicant_rating}`] = (data[`Rating ${jobApplicantDetails.value.applicant_rating}`] || 0) + 1;
  } else {
    data['No Rating'] = (data['No Rating'] || 0) + 1;
  }
  return getPieChartOptions(
    'Applicant Rating',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const salaryExpectationChartOptions = computed(() => {
  const lower = jobApplicantDetails.value.lower_range || 0;
  const upper = jobApplicantDetails.value.upper_range || 0;
  const currency = jobApplicantDetails.value.currency || 'N/A';

  return {
    title: {
      text: 'Salary Expectation Range',
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: function (params) {
        return `Range: ${params[0].value} - ${params[1].value} ${currency}`;
      }
    },
    xAxis: {
      type: 'category',
      data: ['Lower Range', 'Upper Range'],
      axisLabel: {
        rotate: 0,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: `Amount (${currency})`
    },
    series: [
      {
        name: 'Salary Expectation',
        type: 'bar',
        data: [lower, upper],
        itemStyle: {
          color: '#6A5ACD'
        }
      }
    ]
  };
});

const cvPreviewUrl = computed(() => {
  if (jobApplicantDetails.value.resume_link) {
    return jobApplicantDetails.value.resume_link;
  }
  if (typeof jobApplicantDetails.value.resume_attachment === 'string' && jobApplicantDetails.value.resume_attachment) {
    // Assuming Frappe serves files from /files/ or the full URL is provided
    return jobApplicantDetails.value.resume_attachment;
  }
  return null;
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