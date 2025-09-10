<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">Performance Management</h1>
        <h2 id="i5fenh">KRA Details (Add/Edit)</h2>
        <!-- KRA Form -->
        <div class="kra-form">
          <!-- KRA Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-line"></i> KRA Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="title">Title</label>
                <input type="text" id="title" name="title" v-model="kraDetails.title" class="shadow-border"/>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column full-width">
                <label for="description">Description</label>
                <textarea id="description" name="description" v-model="kraDetails.description" class="shadow-border"></textarea>
              </div>
            </div>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteKRA" v-if="isEditMode"><i class="fa-solid fa-trash"></i> Delete KRA</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveKRA"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button" @click="goToAppraisalList">Appraisals</button>
        <button type="button" @click="goToAppraisalCycleList">Appraisal Cycles</button>
        <button type="button" @click="goToGoalList">Goals</button>
        <button type="button" class="active">KRAs</button>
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

const kraDetails = ref({
  title: '',
  description: '',
});

const route = useRoute();
const router = useRouter();
const kraName = ref(route.params.name);
const isEditMode = computed(() => !!kraName.value);

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: kraDetailsData, error: kraDetailsError, isFetching: isFetchingKRADetails, execute: fetchKRADetails } = useFrappeFetch(() => kraName.value ? `/api/resource/KRA/${kraName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'KRA details'),
});

const saveKRAData = ref(null);
const saveKRAError = ref(null);
const isSavingKRA = ref(false);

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

    if (kraName.value) {
      // Existing document: fetch full details
      await fetchKRADetails();
    } else {
      // New document: reset to default empty state
      kraDetails.value = {
        title: '',
        description: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          kraDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("KRA Details updated with query data:", kraDetails.value);
    }
  } catch (error) {
    console.error("Error fetching data in KRADetailsView:", error);
  }
};

const saveKRA = async () => {
  if (!kraDetails.value.title) {
    alert("Title is required.");
    return;
  }

  isSavingKRA.value = true;
  saveKRAError.value = null;

  try {
    const url = kraName.value
      ? `/api/resource/KRA/${kraName.value}`
      : `/api/resource/KRA`;
    const method = kraName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(kraDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, kraDetails.value);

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
    saveKRAData.value = data;
    console.log("KRA saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveKRAError.value = error;
    console.error("Error saving KRA:", error);
    alert("Error saving KRA: " + error.message);
  } finally {
    isSavingKRA.value = false;
  }
};

const deleteKRA = async () => {
  if (!confirm("Are you sure you want to delete this KRA?")) {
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

    const response = await fetch(`/api/resource/KRA/${kraName.value}`, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    alert("KRA deleted successfully!");
    router.push({ name: 'kra-list' });
  } catch (error) {
    console.error("Error deleting KRA:", error);
    alert("Error deleting KRA: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'kra-list' });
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

const goToAppraisalTemplateList = () => {
  router.push({ name: 'appraisal-template-list' });
};

const goToEmployeePerformanceFeedbackList = () => {
  router.push({ name: 'employee-performance-feedback-list' });
};

onMounted(() => {
  fetchData();
});

watch(kraDetailsData, (newData) => {
  if (newData) {
    // Merge newData into kraDetails.value instead of overwriting
    Object.assign(kraDetails.value, newData);
    console.log("KRA Details data updated from API:", kraDetails.value);
  } else {
    console.log("KRA Details data from API is null or empty.");
    // Do not clear kraDetails.value here, as it might have been pre-filled by initialData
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