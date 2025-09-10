<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Interview Round Details (Add/Edit)</h2>
        <!-- Interview Round Form -->
        <div class="interview-round-form">
          <!-- Interview Round Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-clipboard-check"></i> Interview Round Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="round_name">Round Name</label>
                <input type="text" id="round_name" name="round_name" v-model="interviewRoundDetails.round_name" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="interview_type">Interview Type</label>
                <select id="interview_type" name="interview_type" v-model="interviewRoundDetails.interview_type" class="shadow-border">
                  <option v-for="type in interviewTypeList" :key="type.name" :value="type.name">{{ type.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="expected_average_rating">Expected Average Rating</label>
                <input type="number" id="expected_average_rating" name="expected_average_rating" v-model.number="interviewRoundDetails.expected_average_rating" min="1" max="5" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="designation">Designation</label>
                <select id="designation" name="designation" v-model="interviewRoundDetails.designation" class="shadow-border">
                  <option v-for="desig in designationList" :key="desig.name" :value="desig.name">{{ desig.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Interviewers Table -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-users"></i> Interviewers</h3>
            <button type="button" class="button primary small-button" @click="addInterviewer"><i class="fa-solid fa-plus"></i> Add Interviewer</button>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th>User</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(interviewer, index) in interviewRoundDetails.interviewers" :key="index">
                  <td>
                    <select v-model="interviewer.user" class="shadow-border">
                      <option v-for="user in userList" :key="user.name" :value="user.name">{{ user.full_name }}</option>
                    </select>
                  </td>
                  <td class="actions">
                    <a href="#" title="Remove" class="delete" @click.prevent="removeInterviewer(index)"><i class="fa-solid fa-trash"></i></a>
                  </td>
                </tr>
                <tr v-if="!interviewRoundDetails.interviewers || interviewRoundDetails.interviewers.length === 0">
                  <td colspan="2" style="text-align: center;">No interviewers added.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Expected Skill Set Table -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-lightbulb"></i> Expected Skill Set</h3>
            <button type="button" class="button primary small-button" @click="addExpectedSkillSet"><i class="fa-solid fa-plus"></i> Add Skill</button>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th>Skill</th>
                  <th>Description</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(skill, index) in interviewRoundDetails.expected_skill_set" :key="index">
                  <td>
                    <select v-model="skill.skill" class="shadow-border" @change="fetchSkillDescription(skill)">
                      <option v-for="s in skillList" :key="s.name" :value="s.name">{{ s.name }}</option>
                    </select>
                  </td>
                  <td><textarea v-model="skill.description" class="shadow-border" rows="2" readonly></textarea></td>
                  <td class="actions">
                    <a href="#" title="Remove" class="delete" @click.prevent="removeExpectedSkillSet(index)"><i class="fa-solid fa-trash"></i></a>
                  </td>
                </tr>
                <tr v-if="!interviewRoundDetails.expected_skill_set || interviewRoundDetails.expected_skill_set.length === 0">
                  <td colspan="3" style="text-align: center;">No expected skills added.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Interview Round Overview Dashboard -->
          <div v-if="!isFetchingInterviewRoundDetails && !interviewRoundDetailsError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Interview Round Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="expectedAverageRatingChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="interviewersCountChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="expectedSkillSetChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingInterviewRoundDetails" class="form-section shadow-border">
            <p style="text-align: center;">Loading interview round overview...</p>
          </div>
          <div v-else-if="interviewRoundDetailsError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading interview round overview: {{ interviewRoundDetailsError.message }}</p>
          </div>

          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteInterviewRound" v-if="interviewRoundName"><i class="fa-solid fa-trash"></i> Delete Interview Round</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveInterviewRound"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Interviews</button>
        <button type="button" class="active">Interview Rounds</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="17" />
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

const interviewRoundDetails = ref({
  name: '',
  round_name: '',
  interview_type: '',
  interviewers: [],
  expected_average_rating: 0,
  designation: '',
  expected_skill_set: [],
});

const route = useRoute();
const interviewRoundName = ref(route.params.name);
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: interviewRoundData, error: interviewRoundDetailsError, isFetching: isFetchingInterviewRoundDetails, execute: fetchInterviewRoundDetails } = useFrappeFetch(() => interviewRoundName.value ? `/api/resource/Interview Round/${interviewRoundName.value}?fields=["*","interviewers.*","expected_skill_set.*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'interview round details'),
});

const { data: interviewTypeListData, error: interviewTypeListError, isFetching: isFetchingInterviewTypeList, execute: fetchInterviewTypeList } = useFrappeFetch('/api/resource/Interview Type?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'interview type list'),
});

const { data: userListData, error: userListError, isFetching: isFetchingUserList, execute: fetchUserList } = useFrappeFetch('/api/resource/User?fields=["name","full_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'user list'),
});

const { data: designationListData, error: designationListError, isFetching: isFetchingDesignationList, execute: fetchDesignationList } = useFrappeFetch('/api/resource/Designation?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'designation list'),
});

const { data: skillListData, error: skillListError, isFetching: isFetchingSkillList, execute: fetchSkillList } = useFrappeFetch('/api/resource/Skill?fields=["name","description"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'skill list'),
});

const interviewTypeList = ref([]);
const userList = ref([]);
const designationList = ref([]);
const skillList = ref([]);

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

    if (interviewRoundName.value) {
      // Existing document: fetch full details
      await fetchInterviewRoundDetails();
      console.log("Interview Round Details fetched:", interviewRoundData.value);
    } else {
      // New document: reset to default empty state
      interviewRoundDetails.value = {
        name: '',
        round_name: '',
        interview_type: '',
        interviewers: [],
        expected_average_rating: 0,
        designation: '',
        expected_skill_set: [],
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          interviewRoundDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Interview Round Details updated with query data:", interviewRoundDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchInterviewTypeList();
    await fetchUserList();
    await fetchDesignationList();
    await fetchSkillList();
  } catch (error) {
    console.error("Error fetching data in InterviewRoundDetailsView:", error);
  }
};

const addInterviewer = () => {
  if (!interviewRoundDetails.value.interviewers) {
    interviewRoundDetails.value.interviewers = [];
  }
  interviewRoundDetails.value.interviewers.push({
    user: '',
    // Frappe child table fields
    doctype: 'Interviewer',
    parentfield: 'interviewers',
    parenttype: 'Interview Round',
    idx: interviewRoundDetails.value.interviewers.length + 1,
  });
};

const removeInterviewer = (index) => {
  interviewRoundDetails.value.interviewers.splice(index, 1);
};

const addExpectedSkillSet = () => {
  if (!interviewRoundDetails.value.expected_skill_set) {
    interviewRoundDetails.value.expected_skill_set = [];
  }
  interviewRoundDetails.value.expected_skill_set.push({
    skill: '',
    description: '',
    // Frappe child table fields
    doctype: 'Expected Skill Set',
    parentfield: 'expected_skill_set',
    parenttype: 'Interview Round',
    idx: interviewRoundDetails.value.expected_skill_set.length + 1,
  });
};

const removeExpectedSkillSet = (index) => {
  interviewRoundDetails.value.expected_skill_set.splice(index, 1);
};

const fetchSkillDescription = (skillDetail) => {
  if (skillDetail.skill) {
    const skill = skillList.value.find(s => s.name === skillDetail.skill);
    if (skill) {
      skillDetail.description = skill.description;
    }
  } else {
    skillDetail.description = '';
  }
};

onMounted(() => {
  fetchData();
});

watch(() => route.params.name, (newName) => {
  interviewRoundName.value = newName;
  fetchData();
});

watch(interviewRoundData, (newData) => {
  if (newData) {
    // Merge newData into interviewRoundDetails.value instead of overwriting
    Object.assign(interviewRoundDetails.value, newData);
    // Populate skill descriptions for existing expected_skill_set
    if (interviewRoundDetails.value.expected_skill_set && skillList.value.length > 0) {
      interviewRoundDetails.value.expected_skill_set.forEach(detail => {
        fetchSkillDescription(detail);
      });
    }
    console.log("Interview Round Details data updated from API:", interviewRoundDetails.value);
  } else {
    console.log("Interview Round Details data from API is null or empty.");
    // Do not clear interviewRoundDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(interviewTypeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    interviewTypeList.value = newData;
  } else {
    interviewTypeList.value = [];
  }
}, { immediate: true });

watch(userListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    userList.value = newData;
  } else {
    userList.value = [];
  }
}, { immediate: true });

watch(designationListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    designationList.value = newData;
  } else {
    designationList.value = [];
  }
}, { immediate: true });

watch(skillListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    skillList.value = newData;
    // Update skill descriptions if skill list loads after interview round data
    if (interviewRoundDetails.value.expected_skill_set) {
      interviewRoundDetails.value.expected_skill_set.forEach(detail => {
        fetchSkillDescription(detail);
      });
    }
  } else {
    skillList.value = [];
  }
}, { immediate: true });


const saveInterviewRound = async () => {
  if (!interviewRoundDetails.value.round_name || !interviewRoundDetails.value.interview_type || !interviewRoundDetails.value.designation) {
    alert("Round Name, Interview Type, and Designation are required.");
    return;
  }

  try {
    const url = interviewRoundName.value
      ? `/api/resource/Interview Round/${interviewRoundName.value}`
      : `/api/resource/Interview Round`;
    const method = interviewRoundName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(interviewRoundDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, interviewRoundDetails.value);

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
    console.log("Interview Round saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    console.error("Error saving interview round:", error);
    alert("Error saving interview round: " + error.message);
  }
};

const deleteInterviewRound = async () => {
  if (!confirm("Are you sure you want to delete this Interview Round?")) {
    return;
  }

  try {
    const url = `/api/resource/Interview Round/${interviewRoundName.value}`;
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

    console.log("Interview Round deleted successfully.");
    router.push({ name: 'interview-round-list' });

  } catch (error) {
    console.error("Error deleting interview round:", error);
    alert("Error deleting interview round: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'interview-round-list' });
};

const expectedAverageRatingChartOptions = computed(() => {
  const rating = interviewRoundDetails.value.expected_average_rating;
  const data = [
    { name: 'Expected Average Rating', value: rating }
  ];

  return {
    title: {
      text: 'Expected Average Rating',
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
      data: ['Rating'],
      axisLabel: {
        rotate: 0,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Rating (1-5)',
      min: 0,
      max: 5
    },
    series: [
      {
        name: 'Expected Average Rating',
        type: 'bar',
        data: data.map(item => item.value),
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const interviewersCountChartOptions = computed(() => {
  const count = interviewRoundDetails.value.interviewers ? interviewRoundDetails.value.interviewers.length : 0;
  const data = [
    { name: 'Number of Interviewers', value: count }
  ];

  return {
    title: {
      text: 'Number of Interviewers',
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
      data: ['Interviewers'],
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
        name: 'Number of Interviewers',
        type: 'bar',
        data: data.map(item => item.value),
        itemStyle: {
          color: '#91CC75'
        }
      }
    ]
  };
});

const expectedSkillSetChartOptions = computed(() => {
  const data = {};
  if (interviewRoundDetails.value.expected_skill_set) {
    interviewRoundDetails.value.expected_skill_set.forEach(skill => {
      const skillName = skill.skill || 'Unassigned';
      data[skillName] = (data[skillName] || 0) + 1; // Count occurrences of each skill
    });
  }
  return getPieChartOptions(
    'Expected Skill Set Distribution',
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