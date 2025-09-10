<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Job Opening Details (Add/Edit)</h2>
        <!-- Job Opening Form -->
        <div class="job-opening-form">
          <!-- Job Details Section -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-briefcase"></i> Job Details</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="job_title">Job Title</label>
                <input type="text" id="job_title" name="job_title" v-model="jobOpeningDetails.job_title" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation</label>
                <select id="designation" name="designation" v-model="jobOpeningDetails.designation" class="shadow-border" @change="fetchDesignationDescription">
                  <option v-for="desig in designationList" :key="desig.name" :value="desig.name">{{ desig.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="status">Status</label>
                <select id="status" name="status" v-model="jobOpeningDetails.status" class="shadow-border">
                  <option value="Open">Open</option>
                  <option value="Closed">Closed</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="posted_on">Posted On</label>
                <input type="datetime-local" id="posted_on" name="posted_on" v-model="jobOpeningDetails.posted_on" class="shadow-border"/>
              </div>
              <!-- <div class="form-group gjs-grid-column">
                <label for="closes_on">Closes On</label>
                <input type="date" id="closes_on" name="closes_on" v-model="jobOpeningDetails.closes_on" class="shadow-border"/>
              </div> -->
              <div class="form-group gjs-grid-column">
                <label for="closed_on">Closed On</label>
                <input type="date" id="closed_on" name="closed_on" v-model="jobOpeningDetails.closed_on" class="shadow-border"/>
              </div>
            </div>
          </div>

          <!-- Company Details Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-building"></i> Company Details</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="jobOpeningDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="department">Department</label>
                <select id="department" name="department" v-model="jobOpeningDetails.department" class="shadow-border">
                  <option v-for="dept in departmentList" :key="dept.name" :value="dept.name">{{ dept.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="employment_type">Employment Type</label>
                <select id="employment_type" name="employment_type" v-model="jobOpeningDetails.employment_type" class="shadow-border">
                  <option v-for="type in employmentTypeList" :key="type.name" :value="type.name">{{ type.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="location">Location (Branch)</label>
                <select id="location" name="location" v-model="jobOpeningDetails.location" class="shadow-border">
                  <option v-for="branch in branchList" :key="branch.name" :value="branch.name">{{ branch.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- References Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-link"></i> References</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="staffing_plan">Staffing Plan</label>
                <select id="staffing_plan" name="staffing_plan" v-model="jobOpeningDetails.staffing_plan" class="shadow-border">
                  <option v-for="plan in staffingPlanList" :key="plan.name" :value="plan.name">{{ plan.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="planned_vacancies">Planned number of Positions</label>
                <input type="number" id="planned_vacancies" name="planned_vacancies" v-model.number="jobOpeningDetails.planned_vacancies" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="job_requisition">Job Requisition</label>
                <select id="job_requisition" name="job_requisition" v-model="jobOpeningDetails.job_requisition" class="shadow-border" @change="fetchJobRequisitionVacancies">
                  <option v-for="req in jobRequisitionList" :key="req.name" :value="req.name">{{ req.naming_series }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="vacancies">Vacancies (from Job Requisition)</label>
                <input type="number" id="vacancies" name="vacancies" v-model.number="jobOpeningDetails.vacancies" class="shadow-border" readonly/>
              </div>
            </div>
          </div>

          <!-- Publish Options -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-globe"></i> Publish Options</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <input type="checkbox" id="publish" name="publish" v-model="jobOpeningDetails.publish"/>
                <label for="publish">Publish on website</label>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="route">Route</label>
                <input type="text" id="route" name="route" v-model="jobOpeningDetails.route" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <input type="checkbox" id="publish_applications_received" name="publish_applications_received" v-model="jobOpeningDetails.publish_applications_received"/>
                <label for="publish_applications_received">Publish applications received</label>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="job_application_route">Job Application Webform Route</label>
                <input type="text" id="job_application_route" name="job_application_route" v-model="jobOpeningDetails.job_application_route" class="shadow-border"/>
              </div>
            </div>
          </div>

          <!-- Description Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-align-left"></i> Description</h3>
            <div class="form-group full-width">
              <label for="description">Job Profile, Qualifications, etc.</label>
              <!-- <textarea id="description" name="description" v-model="jobOpeningDetails.description" class="shadow-border" rows="5"></textarea> -->
              <TextEditor
                  editor-class="text-editor shadow-border form-section"
                  :content="jobOpeningDetails.description"
                  placeholder="Type something..."
                  @change="(val) => (jobOpeningDetails.description = val)"
                  :bubbleMenu="true"
                  :fixed-menu="true"
                />
              
            </div>
          </div>

          <!-- Salary Range Section -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-money-bill-wave"></i> Salary Range</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="currency">Currency</label>
                <select id="currency" name="currency" v-model="jobOpeningDetails.currency" class="shadow-border">
                  <option v-for="curr in currencyList" :key="curr.name" :value="curr.name">{{ curr.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="lower_range">Lower Range</label>
                <input type="number" id="lower_range" name="lower_range" v-model.number="jobOpeningDetails.lower_range" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="upper_range">Upper Range</label>
                <input type="number" id="upper_range" name="upper_range" v-model.number="jobOpeningDetails.upper_range" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="salary_per">Salary Per</label>
                <select id="salary_per" name="salary_per" v-model="jobOpeningDetails.salary_per" class="shadow-border">
                  <option value="Month">Month</option>
                  <option value="Year">Year</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <input type="checkbox" id="publish_salary_range" name="publish_salary_range" v-model="jobOpeningDetails.publish_salary_range"/>
                <label for="publish_salary_range">Publish Salary Range</label>
              </div>
            </div>
          </div>

          <!-- Job Opening Post Section -->
          <div v-if="jobOpeningName" class="form-section shadow-border">
            <h3><i class="fa-solid fa-share-nodes"></i> Job Opening Posts</h3>
            <div v-if="isFetchingJobOpeningPost" class="loading-message">
              <p>Loading Job Opening Post details...</p>
            </div>
            <div v-else-if="jobOpeningPostError" class="error-message">
              <p style="color: red;">Error loading Job Opening Post: {{ jobOpeningPostError.message }}</p>
            </div>
            <div v-else-if="facebookPostId || xPostId" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="facebook_post_id">Facebook Post ID</label>
                <input type="text" id="facebook_post_id" name="facebook_post_id" v-model="facebookPostId" class="shadow-border" readonly/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="x_post_id">X (Twitter) Post ID</label>
                <input type="text" id="x_post_id" name="x_post_id" v-model="xPostId" class="shadow-border" readonly/>
              </div>
            </div>
            <div v-else class="no-data-message">
              <p>No Job Opening Post found for this Job Opening.</p>
            </div>
          </div>

          <!-- Job Opening Overview Dashboard -->
          <div v-if="!isFetchingJobOpeningDetails && !jobOpeningDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Job Opening Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="vacanciesByDesignationChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="jobOpeningStatusChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="jobOpeningDepartmentChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="salaryRangeChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingJobOpeningDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading job opening overview...</p>
          </div>
          <div v-else-if="jobOpeningDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading job opening overview: {{ jobOpeningDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteJobOpening" v-if="jobOpeningName"><i class="fa-solid fa-trash"></i> Delete Job Opening</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveJobOpening"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Staffing Plans</button>
        <button type="button">Job Requisitions</button>
        <button type="button" class="active">Job Openings</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="14" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch,TextEditor } from "frappe-ui";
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

const jobOpeningDetails = ref({
  name: '',
  job_title: '',
  designation: '',
  status: 'Open',
  posted_on: null,
  closes_on: null,
  closed_on: null,
  company: '',
  department: '',
  employment_type: '',
  location: '',
  staffing_plan: '',
  planned_vacancies: 0,
  job_requisition: '',
  vacancies: 0,
  publish: 0,
  route: '',
  publish_applications_received: 0,
  job_application_route: '',
  description: '',
  currency: '',
  lower_range: 0,
  upper_range: 0,
  salary_per: 'Month',
  publish_salary_range: 0,
});

const facebookPostId = ref('');
const xPostId = ref('');

const route = useRoute();
const jobOpeningName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: jobOpeningData, error: jobOpeningDetailsError, isFetching: isFetchingJobOpeningDetails, execute: fetchJobOpeningDetails } = useFrappeFetch(() => jobOpeningName.value ? `/api/resource/Job Opening/${jobOpeningName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'job opening details'),
});

const { data: designationListData, error: designationListError, isFetching: isFetchingDesignationList, execute: fetchDesignationList } = useFrappeFetch('/api/resource/Designation?fields=["name","description"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'designation list'),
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

const { data: employmentTypeListData, error: employmentTypeListError, isFetching: isFetchingEmploymentTypeList, execute: fetchEmploymentTypeList } = useFrappeFetch('/api/resource/Employment Type?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employment type list'),
});

const { data: branchListData, error: branchListError, isFetching: isFetchingBranchList, execute: fetchBranchList } = useFrappeFetch('/api/resource/Branch?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'branch list'),
});

const { data: staffingPlanListData, error: staffingPlanListError, isFetching: isFetchingStaffingPlanList, execute: fetchStaffingPlanList } = useFrappeFetch('/api/resource/Staffing Plan?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'staffing plan list'),
});

const { data: jobRequisitionListData, error: jobRequisitionListError, isFetching: isFetchingJobRequisitionList, execute: fetchJobRequisitionList } = useFrappeFetch('/api/resource/Job Requisition?fields=["name","no_of_positions","naming_series"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'job requisition list'),
});

const { data: currencyListData, error: currencyListError, isFetching: isFetchingCurrencyList, execute: fetchCurrencyList } = useFrappeFetch('/api/resource/Currency?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'currency list'),
});

const { data: jobOpeningPostData, error: jobOpeningPostError, isFetching: isFetchingJobOpeningPost, execute: fetchJobOpeningPost } = useFrappeFetch(() => jobOpeningName.value ? `/api/resource/Job Opening Post?filters=[["job_opening","=","${jobOpeningName.value}"]]&fields=["name","facebook_post_id","x_post_id"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'job opening post'),
});

const designationList = ref([]);
const companyList = ref([]);
const departmentList = ref([]);
const employmentTypeList = ref([]);
const branchList = ref([]);
const staffingPlanList = ref([]);
const jobRequisitionList = ref([]);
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

    if (jobOpeningName.value) {
      // Existing document: fetch full details
      await fetchJobOpeningDetails();
      console.log("Job Opening Details fetched:", jobOpeningData.value);
    } else {
      // New document: reset to default empty state
      jobOpeningDetails.value = {
        name: '',
        job_title: '',
        designation: '',
        status: 'Open',
        posted_on: null,
        closes_on: null,
        closed_on: null,
        company: '',
        department: '',
        employment_type: '',
        location: '',
        staffing_plan: '',
        planned_vacancies: 0,
        job_requisition: '',
        vacancies: 0,
        publish: 0,
        route: '',
        publish_applications_received: 0,
        job_application_route: '',
        description: '',
        currency: '',
        lower_range: 0,
        upper_range: 0,
        salary_per: 'Month',
        publish_salary_range: 0,
      };
      facebookPostId.value = '';
      xPostId.value = '';
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          jobOpeningDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Job Opening Details updated with query data:", jobOpeningDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchDesignationList();
    await fetchCompanyList();
    await fetchDepartmentList();
    await fetchEmploymentTypeList();
    await fetchBranchList();
    await fetchStaffingPlanList();
    await fetchJobRequisitionList();
    await fetchCurrencyList();
    
    if (jobOpeningName.value) {
      await fetchJobOpeningPost();
      console.log("Job Opening Post fetched:", jobOpeningPostData.value);
    }

  } catch (error) {
    console.error("Error fetching data in JobOpeningDetailsView:", error);
  }
};

const fetchDesignationDescription = () => {
  if (jobOpeningDetails.value.designation) {
    const designation = designationList.value.find(d => d.name === jobOpeningDetails.value.designation);
    // if (designation) {
    //   jobOpeningDetails.value.description = designation.description;
    // }
  } else {
    // jobOpeningDetails.value.description = '';
  }
};

const fetchJobRequisitionVacancies = () => {
  if (jobOpeningDetails.value.job_requisition) {
    const jobRequisition = jobRequisitionList.value.find(req => req.name === jobOpeningDetails.value.job_requisition);
    if (jobRequisition) {
      jobOpeningDetails.value.vacancies = jobRequisition.no_of_positions;
    }
  } else {
    jobOpeningDetails.value.vacancies = 0;
  }
};

onMounted(() => {
  fetchData();
  applyDynamicStyles();
});

const applyDynamicStyles = () => {
  const applyStyles = () => {
    const elements = document.querySelectorAll('.inline-flex.border');
    if (elements.length > 0) {
      elements.forEach(element => {
        console.log("Clearing all styles and classes from child elements and applying new styles to element:", element);
        // Clear all existing inline styles
        element.removeAttribute('style');
        // Clear all classes
        element.removeAttribute('class');
        // Apply new styles
        element.style.setProperty('display', 'flex', 'important');
        element.style.setProperty('flex-direction', 'row', 'important');
        element.style.setProperty('flex-wrap', 'wrap', 'important');
        element.style.setProperty('gap', '0.5rem', 'important');
        element.style.setProperty('align-items', 'center', 'important');
        element.style.setProperty('padding', '5px', 'important');


        // Clear styles and classes for all child elements
        Array.from(element.children).forEach(child => {
          if (child instanceof HTMLElement) {
            child.removeAttribute('style');
            child.removeAttribute('class');
          }
          child.style.setProperty('display', 'flex', 'important');
          child.style.setProperty('flex-direction', 'row', 'important');
          child.style.setProperty('flex-wrap', 'wrap', 'important');
          element.style.setProperty('gap', '5px', 'important');
          child.style.setProperty('align-items', 'center', 'important');
        });
      });
      return true; // Styles applied, can disconnect observer
    }
    return false; // No elements found yet
  };

  // Attempt to apply styles immediately in case elements are already present
  if (applyStyles()) {
    return;
  }

  // If not found immediately, observe for DOM changes
  const observer = new MutationObserver((mutations, obs) => {
    console.log("Observing");
    if (applyStyles()) {
      obs.disconnect(); // Disconnect once elements are found and styled
    }
  });

  observer.observe(document.body, {
    childList: true,
    subtree: true
  });
};

watch(() => route.params.name, (newName) => {
  jobOpeningName.value = newName;
  fetchData();
});

watch(jobOpeningData, (newData) => {
  if (newData) {
    // Merge newData into jobOpeningDetails.value instead of overwriting
    Object.assign(jobOpeningDetails.value, newData);
    fetchDesignationDescription(); // Update description on load if designation is set
    fetchJobRequisitionVacancies(); // Update vacancies on load if job requisition is set
    console.log("Job Opening Details data updated from API:", jobOpeningDetails.value);
  } else {
    console.log("Job Opening Details data from API is null or empty.");
    // Do not clear jobOpeningDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(designationListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    designationList.value = newData;
    fetchDesignationDescription(); // Update description if designation list loads after job opening data
  } else {
    designationList.value = [];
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

watch(employmentTypeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employmentTypeList.value = newData;
  } else {
    employmentTypeList.value = [];
  }
}, { immediate: true });

watch(branchListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    branchList.value = newData;
  } else {
    branchList.value = [];
  }
}, { immediate: true });

watch(staffingPlanListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    staffingPlanList.value = newData;
  } else {
    staffingPlanList.value = [];
  }
}, { immediate: true });

watch(jobRequisitionListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobRequisitionList.value = newData;
    fetchJobRequisitionVacancies(); // Update vacancies if job requisition list loads after job opening data
  } else {
    jobRequisitionList.value = [];
  }
}, { immediate: true });

watch(currencyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    currencyList.value = newData;
  } else {
    currencyList.value = [];
  }
}, { immediate: true });

watch(jobOpeningPostData, (newData) => {
  if (newData && Array.isArray(newData) && newData.length > 0) {
    const postData = newData[0];
    facebookPostId.value = postData.facebook_post_id || '';
    xPostId.value = postData.x_post_id || '';
    console.log("Job Opening Post data updated from API:", postData);
  } else {
    facebookPostId.value = '';
    xPostId.value = '';
    console.log("Job Opening Post data from API is null or empty.");
  }
}, { immediate: true });


const saveJobOpening = async () => {
  if (!jobOpeningDetails.value.job_title || !jobOpeningDetails.value.designation || !jobOpeningDetails.value.status || !jobOpeningDetails.value.company || !jobOpeningDetails.value.department) {
    alert("Job Title, Designation, Status, Company, and Department are required.");
    return;
  }

  try {
    const url = jobOpeningName.value
      ? `/api/resource/Job Opening/${jobOpeningName.value}`
      : `/api/resource/Job Opening`;
    const method = jobOpeningName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(jobOpeningDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, jobOpeningDetails.value);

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
    console.log("Job Opening saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving job opening:", error);
    alert("Error saving job opening: " + error.message);
  }
};

const deleteJobOpening = async () => {
  if (!confirm("Are you sure you want to delete this Job Opening?")) {
    return;
  }

  try {
    const url = `/api/resource/Job Opening/${jobOpeningName.value}`;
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

    console.log("Job Opening deleted successfully.");
    router.push({ name: 'job-opening-list' });

  } catch (error) {
    console.error("Error deleting job opening:", error);
    alert("Error deleting job opening: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'job-opening-list' });
};

const vacanciesByDesignationChartOptions = computed(() => {
  const data = {};
  if (jobOpeningDetails.value.designation) {
    data[jobOpeningDetails.value.designation] = (data[jobOpeningDetails.value.designation] || 0) + (jobOpeningDetails.value.vacancies || 0);
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + (jobOpeningDetails.value.vacancies || 0);
  }

  const designations = Object.keys(data).sort();
  const vacancies = designations.map(designation => data[designation]);

  return {
    title: {
      text: 'Vacancies by Designation',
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
      name: 'Number of Vacancies'
    },
    series: [
      {
        name: 'Vacancies',
        type: 'bar',
        data: vacancies,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const jobOpeningStatusChartOptions = computed(() => {
  const data = {};
  if (jobOpeningDetails.value.status) {
    data[jobOpeningDetails.value.status] = (data[jobOpeningDetails.value.status] || 0) + 1;
  } else {
    data['Unknown'] = (data['Unknown'] || 0) + 1;
  }
  return getPieChartOptions(
    'Job Opening Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const jobOpeningDepartmentChartOptions = computed(() => {
  const data = {};
  if (jobOpeningDetails.value.department) {
    data[jobOpeningDetails.value.department] = (data[jobOpeningDetails.value.department] || 0) + 1;
  } else {
    data['Unassigned'] = (data['Unassigned'] || 0) + 1;
  }
  return getPieChartOptions(
    'Job Opening by Department',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const salaryRangeChartOptions = computed(() => {
  const lower = jobOpeningDetails.value.lower_range || 0;
  const upper = jobOpeningDetails.value.upper_range || 0;
  const currency = jobOpeningDetails.value.currency || 'N/A';
  const salaryPer = jobOpeningDetails.value.salary_per || 'N/A';

  return {
    title: {
      text: 'Salary Range',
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
        return `Range: ${params[0].value} - ${params[1].value} ${currency} per ${salaryPer}`;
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
        name: 'Salary',
        type: 'bar',
        data: [lower, upper],
        itemStyle: {
          color: '#6A5ACD'
        }
      }
    ]
  };
});

</script>

<style scoped>

.inline-flex.border{
  display: flex !important; /* Override inline-flex if present */
  flex-direction: row !important; /* Ensure horizontal layout */
  flex-wrap: wrap;
  gap: 0.5rem; /* Add some space between buttons */
  align-items: center; /* Vertically align items */
}

.text-editor{
  background-color: white22;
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