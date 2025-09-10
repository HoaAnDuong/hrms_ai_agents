<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Interview Type Details (Add/Edit)</h2>
        <!-- Interview Type Form -->
        <div class="interview-type-form">
          <!-- Interview Type Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-clipboard-question"></i> Interview Type Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="name">Interview Type Name</label>
                <input type="text" id="name" name="name" v-model="interviewTypeDetails.name" class="shadow-border"/>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column"> <!-- Span across columns -->
                <label for="description">Description</label>
                <textarea id="description" name="description" v-model="interviewTypeDetails.description" class="shadow-border"></textarea>
              </div>
            </div>
          </div>

          <!-- Interview Type Overview Dashboard -->
          <div v-if="!isFetchingInterviewTypeDetails && !interviewTypeDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Interview Type Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="descriptionLengthChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingInterviewTypeDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading interview type overview...</p>
          </div>
          <div v-else-if="interviewTypeDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading interview type overview: {{ interviewTypeDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteInterviewType" v-if="interviewTypeName"><i class="fa-solid fa-trash"></i> Delete Interview Type</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveInterviewType"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Interviews</button>
        <button type="button" class="active">Interview Types</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="16" />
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

const interviewTypeDetails = ref({
  name: '',
  description: '',
});

const route = useRoute();
const interviewTypeName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: interviewTypeData, error: interviewTypeDetailsError, isFetching: isFetchingInterviewTypeDetails, execute: fetchInterviewTypeDetails } = useFrappeFetch(() => interviewTypeName.value ? `/api/resource/Interview Type/${interviewTypeName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'interview type details'),
});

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

    if (interviewTypeName.value) {
      // Existing document: fetch full details
      await fetchInterviewTypeDetails();
      console.log("Interview Type Details fetched:", interviewTypeData.value);
    } else {
      // New document: reset to default empty state
      interviewTypeDetails.value = {
        name: '',
        description: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          interviewTypeDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Interview Type Details updated with query data:", interviewTypeDetails.value);
    }
  } catch (error) {
    console.error("Error fetching data in InterviewTypeDetailsView:", error);
  }
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  interviewTypeName.value = newName;
  fetchData();
});

watch(interviewTypeData, (newData) => {
  if (newData) {
    // Merge newData into interviewTypeDetails.value instead of overwriting
    Object.assign(interviewTypeDetails.value, newData);
    console.log("Interview Type Details data updated from API:", interviewTypeDetails.value);
  } else {
    console.log("Interview Type Details data from API is null or empty.");
    // Do not clear interviewTypeDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

const saveInterviewType = async () => {
  if (!interviewTypeDetails.value.name) {
    alert("Interview Type Name is required.");
    return;
  }

  try {
    const url = interviewTypeName.value
      ? `/api/resource/Interview Type/${interviewTypeName.value}`
      : `/api/resource/Interview Type`;
    const method = interviewTypeName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(interviewTypeDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, interviewTypeDetails.value);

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
    console.log("Interview Type saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving interview type:", error);
    alert("Error saving interview type: " + error.message);
  }
};

const deleteInterviewType = async () => {
  if (!confirm("Are you sure you want to delete this Interview Type?")) {
    return;
  }

  try {
    const url = `/api/resource/Interview Type/${interviewTypeName.value}`;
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

    console.log("Interview Type deleted successfully.");
    router.push({ name: 'interview-type-list' });

  } catch (error) {
    console.error("Error deleting interview type:", error);
    alert("Error deleting interview type: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'interview-type-list' });
};

const descriptionLengthChartOptions = computed(() => {
  const description = interviewTypeDetails.value.description || '';
  const length = description.length;
  const data = [
    { name: 'Description Length', value: length }
  ];

  return {
    title: {
      text: 'Description Length',
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} characters'
    },
    xAxis: {
      type: 'category',
      data: ['Description Length'],
      axisLabel: {
        rotate: 0,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Characters'
    },
    series: [
      {
        name: 'Description Length',
        type: 'bar',
        data: data.map(item => item.value),
        itemStyle: {
          color: '#5470C6'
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