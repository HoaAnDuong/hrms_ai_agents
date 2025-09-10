<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="iiyyq8x" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="ia5napd">HR Management</h1>
        <h2 id="iqj6ez8">Position Details (Add/Edit)</h2>
        <!-- Position Form -->
        <div class="position-form">
          <!-- Position Details -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-id-badge"></i> Position Information</h3>
            <template v-if="isFetchingDesignation">
              <p style="text-align: center;">Loading Position Details...</p>
            </template>
            <template v-else-if="designationError">
              <p style="text-align: center; color: red;">Error loading position: {{ designationError.message }}</p>
            </template>
            <template v-else-if="designationDetails">
              <div class="form-grid gjs-grid-row">
                <div class="form-group gjs-grid-column">
                  <label for="designation_name">Position Name (Designation)</label>
                  <input type="text" id="designation_name" name="designation_name" v-model="designationDetails.name" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="description-2">Description</label> <!-- Changed id -->
                  <textarea id="description-2" name="description" v-model="designationDetails.description" class="shadow-border"></textarea>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="appraisal_template">Appraisal Template</label>
                  <select id="appraisal_template" name="appraisal_template" v-model="designationDetails.appraisal_template" class="shadow-border">
                    <option v-for="template in appraisalTemplates" :key="template.name" :value="template.name">{{ template.name }}</option>
                  </select>
                </div>
                <div class="table-section shadow-border">
                  <h4>Skills</h4>
                  <table class="data-table">
                    <thead>
                      <tr>
                        <th>Skill Name</th>
                        <th>Proficiency Level</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-if="!designationDetails.skills || designationDetails.skills.length === 0">
                        <td colspan="3" style="text-align: center;">No skills found.</td>
                      </tr>
                      <tr v-for="(skill, index) in designationDetails.skills" :key="skill.name || index">
                        <td><input type="text" v-model="skill.skill_name" class="shadow-border"/></td>
                        <td>
                          <select v-model="skill.proficiency_level" class="shadow-border">
                            <option value="Beginner">Beginner</option>
                            <option value="Intermediate">Intermediate</option>
                            <option value="Advanced">Advanced</option>
                            <option value="Expert">Expert</option>
                          </select>
                        </td>
                        <td><button type="button" class="danger-small" @click="deleteSkillRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                      </tr>
                    </tbody>
                  </table>
                  <button type="button" class="primary-small" @click="addSkillRow"><i class="fa-solid fa-plus"></i> Add Skill</button>
                </div>
              </div>
            </template>
          </div>
          <!-- Position Overview Dashboard -->
          <div v-if="!isFetchingDesignationEmployees && !designationEmployeesError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Position Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="totalEmployeesChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="employeesByDepartmentChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column">
                <EChartsWrapper
                  :options="employeesByStatusChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="employeesByDepartmentAndGradeChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="employeesByDepartmentAndBranchChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingDesignationEmployees" class="form-section shadow-border">
            <p style="text-align: center;">Loading position overview...</p>
          </div>
          <div v-else-if="designationEmployeesError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading position overview: {{ designationEmployeesError.message }}</p>
          </div>
          <!-- Employee List Section -->
          <div id="imaondg" class="form-section employee-list-section shadow-border">
            <h4><i class="fa-solid fa-users"></i> Employees with this Position</h4> <!-- Corrected icon -->
            <div class="employee-list-actions">
              <button type="button" @click="assignEmployeeToPosition"><i class="fa-solid fa-user-plus"></i> Assign Employee to Position</button>
            </div>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th>Employee ID</th>
                  <th>Full Name</th>
                  <th>Department</th>
                  <th>Grade</th>
                  <th>Branch</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <template v-if="isFetchingDesignation">
                   <tr>
                    <td colspan="4" style="text-align: center;">Loading employees...</td>
                  </tr>
                </template>
                 <template v-else-if="designationError">
                   <tr>
                    <td colspan="4" style="text-align: center; color: red;">Error loading employees: {{ designationError.message }}</td>
                  </tr>
                </template>
                <template v-else-if="!designationEmployees || designationEmployees.length === 0">
                  <tr>
                    <td colspan="6" style="text-align: center;">No employees found with this position.</td>
                  </tr>
                </template>
                <template v-else>
                  <tr v-for="employee in designationEmployees" :key="employee.name">
                    <td>
                      <router-link :to="{ name: 'employee-profile', params: { id: employee.name } }">{{ employee.name }}</router-link>
                    </td>
                    <td>{{ employee.employee_name }}</td>
                    <td>
                      <router-link :to="{ name: 'department-details', params: { name: employee.department } }">{{ employee.department }}</router-link>
                    </td>
                    <td>{{ employee.grade || 'N/A' }}</td>
                    <td>{{ employee.branch || 'N/A' }}</td>
                    <td class="actions">
                      <a href="#" title="Remove from Position"><i class="fa-solid fa-user-minus"></i></a>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
          </div>
          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deletePosition"><i class="fa-solid fa-trash"></i> Delete Position</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveDesignation"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Departments</button>
        <button type="button" class="active">Positions</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="3" />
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

const route = useRoute();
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

const designationName = ref(route.params.name); // Assuming route parameter is 'name'

const designationDetails = ref({
  name: '',
  description: '',
  appraisal_template: '',
  skills: [], // Initialize as empty array for the table
});
const designationEmployees = ref([]); // Initialize as empty array
const appraisalTemplates = ref([]);

const addSkillRow = () => {
  if (!designationDetails.value.skills) {
    designationDetails.value.skills = [];
  }
  designationDetails.value.skills.push({
    skill_name: '',
    proficiency_level: '',
    doctype: 'Designation Skill', // Assuming a doctype name for the child table
    parentfield: 'skills',
    parenttype: 'Designation',
    idx: designationDetails.value.skills.length + 1,
  });
};

const deleteSkillRow = (index) => {
  designationDetails.value.skills.splice(index, 1);
};

const assignEmployeeToPosition = () => {
  router.push({
    name: 'employee-profile',
    query: {
      initialData: JSON.stringify({ designation: designationDetails.value.name })
    }
  });
};

const employeeCount = computed(() => designationEmployees.value.length);

const totalEmployeesChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Employees',
      left: 'center',
      top: 'center',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    series: [
      {
        type: 'gauge',
        startAngle: 90,
        endAngle: -270,
        pointer: {
          show: false
        },
        progress: {
          show: true,
          overlap: false,
          roundCap: true,
          clip: false,
          itemStyle: {
            borderWidth: 1,
            borderColor: '#4682B4'
          }
        },
        axisLine: {
          lineStyle: {
            width: 10
          }
        },
        splitLine: {
          show: false
        },
        axisTick: {
          show: false
        },
        axisLabel: {
          show: false
        },
        data: [
          {
            value: employeeCount.value,
            name: 'Employees',
            title: {
              offsetCenter: ['0%', '-20%']
            },
            detail: {
              offsetCenter: ['0%', '0%']
            }
          }
        ],
        detail: {
          fontSize: 30,
          fontWeight: 'bolder',
          formatter: '{value}',
          color: 'inherit'
        }
      }
    ]
  };
});

const employeesByDepartmentChartOptions = computed(() => {
  const data = {};
  designationEmployees.value.forEach(employee => {
    const department = employee.department || 'Unassigned';
    data[department] = (data[department] || 0) + 1;
  });
  return getPieChartOptions(
    'Employees by Department',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const employeesByStatusChartOptions = computed(() => {
  const data = {};
  designationEmployees.value.forEach(employee => {
    const status = employee.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return getPieChartOptions(
    'Employees by Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const employeesByDepartmentAndGradeChartOptions = computed(() => {
  const grades = [...new Set(designationEmployees.value.map(e => e.grade || 'Unassigned'))].sort();
  const departments = [...new Set(designationEmployees.value.map(e => e.department || 'Unassigned'))].sort();

  const dataMap = {};
  grades.forEach(grade => {
    dataMap[grade] = {};
    departments.forEach(department => {
      dataMap[grade][department] = designationEmployees.value.filter(
        e => (e.grade || 'Unassigned') === grade && (e.department || 'Unassigned') === department
      ).length;
    });
  });

  const series = departments.map(department => {
    return {
      name: department,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: grades.map(grade => dataMap[grade][department] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Department and Grade',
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
      },
      formatter: function (params) {
        let res = params[0].name + '<br/>';
        let total = 0;
        params.forEach(item => {
          res += item.marker + item.seriesName + ': ' + item.value + '<br/>';
          total += item.value;
        });
        res += 'Total: ' + total;
        return res;
      }
    },
    legend: {
      data: departments,
      bottom: '0%',
      left: 'center',
      type: 'scroll',
      orient: 'horizontal',
      width: '80%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: grades,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Employees'
    },
    series: series
  };
});

const employeesByDepartmentAndBranchChartOptions = computed(() => {
  const branches = [...new Set(designationEmployees.value.map(e => e.branch || 'Unassigned'))].sort();
  const departments = [...new Set(designationEmployees.value.map(e => e.department || 'Unassigned'))].sort();

  const dataMap = {};
  departments.forEach(department => {
    dataMap[department] = {};
    branches.forEach(branch => {
      dataMap[department][branch] = designationEmployees.value.filter(
        e => (e.department || 'Unassigned') === department && (e.branch || 'Unassigned') === branch
      ).length;
    });
  });

  const series = branches.map(branch => {
    return {
      name: branch,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: departments.map(department => dataMap[department][branch] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Department and Branch',
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'axis', // Change trigger to 'axis' for stacked bar charts
      axisPointer: {
        type: 'shadow'
      },
      formatter: function (params) {
        let res = params[0].name + '<br/>';
        let total = 0;
        params.forEach(item => {
          res += item.marker + item.seriesName + ': ' + item.value + '<br/>';
          total += item.value;
        });
        res += 'Total: ' + total;
        return res;
      }
    },
    legend: {
      data: branches,
      bottom: '0%',
      left: 'center',
      type: 'scroll',
      orient: 'horizontal',
      width: '80%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '20%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: departments,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Employees'
    },
    series: series
  };
});

const { data: designationEmployeesData, error: designationEmployeesError, isFetching: isFetchingDesignationEmployees, execute: fetchDesignationEmployees } = useFrappeFetch(() => `/api/resource/Employee?fields=["name","employee_name","department","grade","branch"]&filters=[["designation","=",${JSON.stringify(designationName.value)}]]&limit_page_length=1000`, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false, // Don't fetch immediately, wait for designationName
});

const { data: designationData, error: designationError, isFetching: isFetchingDesignation, execute: fetchDesignation } = useFrappeFetch(() => `/api/resource/Designation/${designationName.value}?fields=["name","description"]`, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
});

const { data: appraisalTemplateListData, error: appraisalTemplateListError, isFetching: isFetchingAppraisalTemplateList, execute: fetchAppraisalTemplateList } = useFrappeFetch('/api/resource/Appraisal Template?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => {
    if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
      console.warn(`Fetch request for appraisal template list aborted:`, ctx.error.message);
      return undefined;
    }
    console.error(`Error fetching appraisal template list:`, ctx.error);
    return ctx;
  },
});

watch(designationData, (newData) => {
  if (newData) {
    designationDetails.value = newData;
    console.log("Designation Details data updated:", designationDetails.value);
  } else {
    designationDetails.value = {
      name: '',
      description: '',
      appraisal_template: '',
      skills: [],
    };
    console.log("Designation Details data is null or empty, initializing to empty object with defaults.");
  }
}, { immediate: true });

watch(designationError, (newError) => {
  if (newError) {
    console.error("Error fetching designation details:", newError);
  }
});

watch(appraisalTemplateListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    appraisalTemplates.value = newData;
    console.log("Appraisal Template List data updated for dropdown:", appraisalTemplates.value);
  } else {
    appraisalTemplates.value = [];
    console.log("Appraisal Template List data for dropdown is null or not an array.");
  }
}, { immediate: true });

watch(appraisalTemplateListError, (newError) => {
  if (newError instanceof DOMException && newError.name === 'AbortError') {
    appraisalTemplateListError.value = null;
  } else if (newError) {
    console.error("Error fetching appraisal template list for dropdown:", newError);
  }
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

    if (designationName.value) {
      // Existing document: fetch full details
      await fetchDesignation();
      console.log("Designation Details fetched:", designationData.value);
      await fetchDesignationEmployees();
      console.log("Designation Employees fetched:", designationEmployeesData.value);
    } else {
      // New document: reset to default empty state
      designationDetails.value = {
        name: '',
        description: '',
        appraisal_template: '',
        skills: [],
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          designationDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Position Details updated with query data:", designationDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchAppraisalTemplateList();
    console.log("Appraisal Template List fetched:", appraisalTemplateListData.value);
  } catch (error) {
    console.error("Error fetching data in PositionDetailsView:", error);
  }
};

const router = useRouter();

const deletePosition = async () => {
  if (!designationName.value) {
    alert("Cannot delete a position that has not been saved.");
    return;
  }

  if (!confirm(`Are you sure you want to delete position "${designationDetails.value.name}"?`)) {
    return;
  }

  try {
    const url = `/api/resource/Designation/${designationName.value}`;
    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending DELETE request to ${url}`);

    const response = await fetch(url, {
      method: 'DELETE',
      headers: headers,
    });

    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }

    console.log("Position deleted successfully.");
    router.push({ name: 'position-list' }); // Navigate back to the list page

  } catch (error) {
    console.error("Error deleting position:", error);
    alert("Error deleting position: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'position-list' });
};

const saveDesignationData = ref(null);
const saveDesignationError = ref(null);
const isSavingDesignation = ref(false);

const saveDesignation = async () => {
  if (!designationDetails.value.name) {
    alert("Position Name (Designation) is required.");
    return;
  }

  isSavingDesignation.value = true;
  saveDesignationError.value = null;

  try {
    const url = designationName.value
      ? `/api/resource/Designation/${designationName.value}`
      : `/api/resource/Designation`;
    const method = designationName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(designationDetails.value);

    console.log(`Sending ${method} request to ${url} with body:`, designationDetails.value);
    console.log("JSON stringified body:", bodyContent);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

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
    saveDesignationData.value = data;
    console.log("Designation saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveDesignationError.value = error;
    console.error("Error saving designation:", error);
    alert("Error saving designation: " + error.message);
  } finally {
    isSavingDesignation.value = false;
  }
};

watch(saveDesignationData, (newData) => {
  if (newData) {
    console.log("Designation saved successfully:", newData);
  }
});

watch(saveDesignationError, (newError) => {
  if (newError) {
    console.error("Error saving designation:", newError);
  }
});

onMounted(() => {
  fetchData();
});

watch(designationEmployeesData, (newData) => {
  if (newData && Array.isArray(newData)) {
    designationEmployees.value = newData;
    console.log("Designation Employees fetched:", designationEmployees.value);
  } else {
    designationEmployees.value = [];
    console.log("Designation Employees data is null or not an array.");
  }
}, { immediate: true });

watch(designationEmployeesError, (newError) => {
  if (newError) {
    console.error("Error fetching designation employees:", newError);
  }
});

watch(() => route.params.name, (newName) => {
  designationName.value = newName;
  fetchData();
});

watch(designationData, (newData) => {
  if (newData) {
    // Merge newData into designationDetails.value instead of overwriting
    Object.assign(designationDetails.value, newData);
    console.log("Designation Details data updated from API:", designationDetails.value);
  } else {
    console.log("Designation Details data from API is null or empty.");
    // Do not clear designationDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });

watch(designationEmployeesData, (newData) => {
  if (newData && Array.isArray(newData)) {
    designationEmployees.value = newData;
    console.log("Designation Employees fetched:", designationEmployees.value);
  } else {
    designationEmployees.value = [];
    console.log("Designation Employees data is null or not an array.");
  }
}, { immediate: true });

watch(designationError, (newError) => {
  if (newError) {
    console.error("Error fetching designation details:", newError);
  }
});

watch(designationEmployeesError, (newError) => {
  if (newError) {
    console.error("Error fetching designation employees:", newError);
  }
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

.table-section {
  margin-top: 20px; /* Adjust as needed */
  margin-bottom: 20px; /* Adjust as needed */
  padding: 10px;
  overflow-x: scroll;
}
</style>