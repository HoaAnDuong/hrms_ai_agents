<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Job Offer Details (Add/Edit)</h2>
        <!-- Job Offer Form -->
        <div class="job-offer-form">
          <!-- Details Section -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-handshake"></i> Job Offer Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="job_applicant">Job Applicant</label>
                <select id="job_applicant" name="job_applicant" v-model="jobOfferDetails.job_applicant" class="shadow-border" @change="fetchJobApplicantDetails">
                  <option v-for="applicant in jobApplicantList" :key="applicant.name" :value="applicant.name">{{ applicant.applicant_name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="applicant_name">Applicant Name (from Applicant)</label>
                <input type="text" id="applicant_name" name="applicant_name" v-model="jobOfferDetails.applicant_name" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="applicant_email">Applicant Email (from Applicant)</label>
                <input type="email" id="applicant_email" name="applicant_email" v-model="jobOfferDetails.applicant_email" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="status">Status</label>
                <select id="status" name="status" v-model="jobOfferDetails.status" class="shadow-border">
                  <option value="Awaiting Response">Awaiting Response</option>
                  <option value="Accepted">Accepted</option>
                  <option value="Rejected">Rejected</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="offer_date">Offer Date</label>
                <input type="date" id="offer_date" name="offer_date" v-model="jobOfferDetails.offer_date" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation (from Applicant)</label>
                <input type="text" id="designation" name="designation" v-model="jobOfferDetails.designation" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="jobOfferDetails.company" class="shadow-border" @change="fetchCompanyLetterHead">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="amended_from">Amended From</label>
                <select id="amended_from" name="amended_from" v-model="jobOfferDetails.amended_from" class="shadow-border">
                  <option v-for="offer in jobOfferList" :key="offer.name" :value="offer.name">{{ offer.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Job Offer Terms Table -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-file-contract"></i> Job Offer Terms</h3>
            <div class="form-group gjs-grid-column">
              <label for="job_offer_term_template">Job Offer Term Template</label>
              <select id="job_offer_term_template" name="job_offer_term_template" v-model="jobOfferDetails.job_offer_term_template" class="shadow-border" @change="fetchOfferTermsFromTemplate">
                <option v-for="template in jobOfferTermTemplateList" :key="template.name" :value="template.name">{{ template.name }}</option>
              </select>
            </div>
            <button type="button" class="button primary small-button" @click="addJobOfferTerm"><i class="fa-solid fa-plus"></i> Add Term</button>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th>Offer Term</th>
                  <th>Value / Description</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(term, index) in jobOfferDetails.offer_terms" :key="index">
                  <td>
                    <select v-model="term.offer_term" class="shadow-border">
                      <option v-for="ot in offerTermList" :key="ot.name" :value="ot.name">{{ ot.name }}</option>
                    </select>
                  </td>
                  <td><textarea v-model="term.value" class="shadow-border" rows="2"></textarea></td>
                  <td class="actions">
                    <a href="#" title="Remove" class="delete" @click.prevent="removeJobOfferTerm(index)"><i class="fa-solid fa-trash"></i></a>
                  </td>
                </tr>
                <tr v-if="!jobOfferDetails.offer_terms || jobOfferDetails.offer_terms.length === 0">
                  <td colspan="3" style="text-align: center;">No offer terms added.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Terms and Conditions Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-gavel"></i> Terms and Conditions</h3>
            <div class="form-group gjs-grid-column">
              <label for="select_terms">Select Terms and Conditions</label>
              <select id="select_terms" name="select_terms" v-model="jobOfferDetails.select_terms" class="shadow-border" @change="fetchTermsAndConditions">
                <option v-for="tc in termsAndConditionsList" :key="tc.name" :value="tc.name">{{ tc.name }}</option>
              </select>
            </div>
            <div class="form-group full-width">
              <label for="terms">Terms and Conditions Text</label>
              <textarea id="terms" name="terms" v-model="jobOfferDetails.terms" class="shadow-border" rows="10"></textarea>
            </div>
          </div>

          <!-- Printing Details Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-print"></i> Printing Details</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="letter_head">Letter Head (from Company)</label>
                <input type="text" id="letter_head" name="letter_head" v-model="jobOfferDetails.letter_head" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="select_print_heading">Select Print Heading</label>
                <select id="select_print_heading" name="select_print_heading" v-model="jobOfferDetails.select_print_heading" class="shadow-border">
                  <option v-for="heading in printHeadingList" :key="heading.name" :value="heading.name">{{ heading.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Job Offer Overview Dashboard -->
          <div v-if="!isFetchingJobOfferDetails && !jobOfferDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Job Offer Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="offerStatusChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="offerDesignationChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="offerTermsCountChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingJobOfferDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading job offer overview...</p>
          </div>
          <div v-else-if="jobOfferDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading job offer overview: {{ jobOfferDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteJobOffer" v-if="jobOfferName"><i class="fa-solid fa-trash"></i> Delete Job Offer</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveJobOffer"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Job Applicants</button>
        <button type="button" class="active">Job Offers</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="20" />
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

const jobOfferDetails = ref({
  name: '',
  job_applicant: '',
  applicant_name: '',
  applicant_email: '',
  status: 'Awaiting Response',
  offer_date: null,
  designation: '',
  company: '',
  job_offer_term_template: '',
  offer_terms: [],
  select_terms: '',
  terms: '',
  letter_head: '',
  select_print_heading: '',
  amended_from: '',
});

const route = useRoute();
const jobOfferName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: jobOfferData, error: jobOfferDetailsError, isFetching: isFetchingJobOfferDetails, execute: fetchJobOfferDetails } = useFrappeFetch(() => jobOfferName.value ? `/api/resource/Job Offer/${jobOfferName.value}?fields=["*","offer_terms.*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'job offer details'),
});

const { data: jobApplicantListData, error: jobApplicantListError, isFetching: isFetchingJobApplicantList, execute: fetchJobApplicantList } = useFrappeFetch('/api/resource/Job Applicant?fields=["name","applicant_name","email_id","designation"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job applicant list'),
});

const { data: companyListData, error: companyListError, isFetching: isFetchingCompanyList, execute: fetchCompanyList } = useFrappeFetch('/api/resource/Company?fields=["name","default_letter_head"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'company list'),
});

const { data: jobOfferTermTemplateListData, error: jobOfferTermTemplateListError, isFetching: isFetchingJobOfferTermTemplateList, execute: fetchJobOfferTermTemplateList } = useFrappeFetch('/api/resource/Job Offer Term Template?fields=["name","terms.*"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job offer term template list'),
});

const { data: offerTermListData, error: offerTermListError, isFetching: isFetchingOfferTermList, execute: fetchOfferTermList } = useFrappeFetch('/api/resource/Offer Term?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'offer term list'),
});

const { data: termsAndConditionsListData, error: termsAndConditionsListError, isFetching: isFetchingTermsAndConditionsList, execute: fetchTermsAndConditionsList } = useFrappeFetch('/api/resource/Terms and Conditions?fields=["name","terms"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'terms and conditions list'),
});

const { data: printHeadingListData, error: printHeadingListError, isFetching: isFetchingPrintHeadingList, execute: fetchPrintHeadingList } = useFrappeFetch('/api/resource/Print Heading?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'print heading list'),
});

const { data: jobOfferListForAmendedFromData, error: jobOfferListForAmendedFromError, isFetching: isFetchingJobOfferListForAmendedFrom, execute: fetchJobOfferListForAmendedFrom } = useFrappeFetch('/api/resource/Job Offer?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job offer list for amended from'),
});

const jobApplicantList = ref([]);
const companyList = ref([]);
const jobOfferTermTemplateList = ref([]);
const offerTermList = ref([]);
const termsAndConditionsList = ref([]);
const printHeadingList = ref([]);
const jobOfferList = ref([]);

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

    if (jobOfferName.value) {
      // Existing document: fetch full details
      await fetchJobOfferDetails();
      console.log("Job Offer Details fetched:", jobOfferData.value);
    } else {
      // New document: reset to default empty state
      jobOfferDetails.value = {
        name: '',
        job_applicant: '',
        applicant_name: '',
        applicant_email: '',
        status: 'Awaiting Response',
        offer_date: null,
        designation: '',
        company: '',
        job_offer_term_template: '',
        offer_terms: [],
        select_terms: '',
        terms: '',
        letter_head: '',
        select_print_heading: '',
        amended_from: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          jobOfferDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Job Offer Details updated with query data:", jobOfferDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchJobApplicantList();
    await fetchCompanyList();
    await fetchJobOfferTermTemplateList();
    await fetchOfferTermList();
    await fetchTermsAndConditionsList();
    await fetchPrintHeadingList();
    await fetchJobOfferListForAmendedFrom();
  } catch (error) {
    console.error("Error fetching data in JobOfferDetailsView:", error);
  }
};

const fetchJobApplicantDetails = () => {
  if (jobOfferDetails.value.job_applicant) {
    const applicant = jobApplicantList.value.find(app => app.name === jobOfferDetails.value.job_applicant);
    if (applicant) {
      jobOfferDetails.value.applicant_name = applicant.applicant_name;
      jobOfferDetails.value.applicant_email = applicant.email_id;
      jobOfferDetails.value.designation = applicant.designation;
    }
  } else {
    jobOfferDetails.value.applicant_name = '';
    jobOfferDetails.value.applicant_email = '';
    jobOfferDetails.value.designation = '';
  }
};

const fetchCompanyLetterHead = () => {
  if (jobOfferDetails.value.company) {
    const company = companyList.value.find(comp => comp.name === jobOfferDetails.value.company);
    if (company) {
      jobOfferDetails.value.letter_head = company.default_letter_head;
    }
  } else {
    jobOfferDetails.value.letter_head = '';
  }
};

const fetchOfferTermsFromTemplate = () => {
  if (jobOfferDetails.value.job_offer_term_template) {
    const template = jobOfferTermTemplateList.value.find(temp => temp.name === jobOfferDetails.value.job_offer_term_template);
    if (template && template.terms) {
      jobOfferDetails.value.offer_terms = template.terms.map(term => ({ ...term })); // Deep copy
    }
  } else {
    jobOfferDetails.value.offer_terms = [];
  }
};

const fetchTermsAndConditions = () => {
  if (jobOfferDetails.value.select_terms) {
    const terms = termsAndConditionsList.value.find(tc => tc.name === jobOfferDetails.value.select_terms);
    if (terms) {
      jobOfferDetails.value.terms = terms.terms;
    }
  } else {
    jobOfferDetails.value.terms = '';
  }
};

const addJobOfferTerm = () => {
  if (!jobOfferDetails.value.offer_terms) {
    jobOfferDetails.value.offer_terms = [];
  }
  jobOfferDetails.value.offer_terms.push({
    offer_term: '',
    value: '',
    // Frappe child table fields
    doctype: 'Job Offer Term',
    parentfield: 'offer_terms',
    parenttype: 'Job Offer',
    idx: jobOfferDetails.value.offer_terms.length + 1,
  });
};

const removeJobOfferTerm = (index) => {
  jobOfferDetails.value.offer_terms.splice(index, 1);
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  jobOfferName.value = newName;
  fetchData();
});

watch(jobOfferData, (newData) => {
  if (newData) {
    // Merge newData into jobOfferDetails.value instead of overwriting
    Object.assign(jobOfferDetails.value, newData);
    fetchJobApplicantDetails(); // Update applicant details on load
    fetchCompanyLetterHead(); // Update letter head on load
    // No need to call fetchOfferTermsFromTemplate or fetchTermsAndConditions here
    // as the data is already loaded from the API for existing records.
    console.log("Job Offer Details data updated from API:", jobOfferDetails.value);
  } else {
    console.log("Job Offer Details data from API is null or empty.");
    // Do not clear jobOfferDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(jobApplicantListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobApplicantList.value = newData;
    fetchJobApplicantDetails(); // Update if job applicant list loads after job offer data
  } else {
    jobApplicantList.value = [];
  }
}, { immediate: true });

watch(companyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    companyList.value = newData;
    fetchCompanyLetterHead(); // Update if company list loads after job offer data
  } else {
    companyList.value = [];
  }
}, { immediate: true });

watch(jobOfferTermTemplateListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobOfferTermTemplateList.value = newData;
  } else {
    jobOfferTermTemplateList.value = [];
  }
}, { immediate: true });

watch(offerTermListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    offerTermList.value = newData;
  } else {
    offerTermList.value = [];
  }
}, { immediate: true });

watch(termsAndConditionsListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    termsAndConditionsList.value = newData;
  } else {
    termsAndConditionsList.value = [];
  }
}, { immediate: true });

watch(printHeadingListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    printHeadingList.value = newData;
  } else {
    printHeadingList.value = [];
  }
}, { immediate: true });

watch(jobOfferListForAmendedFromData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobOfferList.value = newData;
  } else {
    jobOfferList.value = [];
  }
}, { immediate: true });


const saveJobOffer = async () => {
  if (!jobOfferDetails.value.job_applicant || !jobOfferDetails.value.status || !jobOfferDetails.value.offer_date || !jobOfferDetails.value.company) {
    alert("Job Applicant, Status, Offer Date, and Company are required.");
    return;
  }

  try {
    const url = jobOfferName.value
      ? `/api/resource/Job Offer/${jobOfferName.value}`
      : `/api/resource/Job Offer`;
    const method = jobOfferName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(jobOfferDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, jobOfferDetails.value);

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
    console.log("Job Offer saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving job offer:", error);
    alert("Error saving job offer: " + error.message);
  }
};

const deleteJobOffer = async () => {
  if (!confirm("Are you sure you want to delete this Job Offer?")) {
    return;
  }

  try {
    const url = `/api/resource/Job Offer/${jobOfferName.value}`;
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

    console.log("Job Offer deleted successfully.");
    router.push({ name: 'job-offer-list' });

  } catch (error) {
    console.error("Error deleting job offer:", error);
    alert("Error deleting job offer: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'job-offer-list' });
};

const offerStatusChartOptions = computed(() => {
  const data = {};
  if (jobOfferDetails.value.status) {
    data[jobOfferDetails.value.status] = (data[jobOfferDetails.value.status] || 0) + 1;
  } else {
    data['Unknown'] = (data['Unknown'] || 0) + 1;
  }
  return getPieChartOptions(
    'Offer Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const offerDesignationChartOptions = computed(() => {
  const data = {};
  if (jobOfferDetails.value.designation) {
    data[jobOfferDetails.value.designation] = (data[jobOfferDetails.value.designation] || 0) + 1;
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + 1;
  }
  return getPieChartOptions(
    'Offer by Designation',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const offerTermsCountChartOptions = computed(() => {
  const count = jobOfferDetails.value.offer_terms ? jobOfferDetails.value.offer_terms.length : 0;
  const data = [
    { name: 'Number of Offer Terms', value: count }
  ];

  return {
    title: {
      text: 'Number of Offer Terms',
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
      data: ['Offer Terms'],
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
        name: 'Number of Offer Terms',
        type: 'bar',
        data: data.map(item => item.value),
        itemStyle: {
          color: '#91CC75'
        }
      }
    ]
  };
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