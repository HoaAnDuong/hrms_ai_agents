<template>
  <div class="main-container gjs-grid-row">
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="iytk87" class="middle-content"> <!-- Added wrapper for independent scrolling -->
        <h1>HR Management</h1>
        <h2 id="iqoww3">Employee List (All)</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="filters gjs-grid-column">
            <select type="text" class="shadow-border" v-model="selectedDepartment" @change="applyFiltersAndSearch">
              <option value="">Filter by Department</option>
              <option v-for="dept in departments" :key="dept.name" :value="dept.name">{{ dept.name }}</option>
            </select>
            <select type="text" class="shadow-border" v-model="selectedPosition" @change="applyFiltersAndSearch">
              <option value="">Filter by Position</option>
              <option v-for="pos in positions" :key="pos.name" :value="pos.name">{{ pos.name }}</option>
            </select>
            <select type="text" class="shadow-border" v-model="selectedStatus" @change="applyFiltersAndSearch">
              <option value="">Filter by Status</option>
              <option value="Active">Active</option>
              <option value="Inactive">Inactive</option>
              <option value="Left">Left</option>
            </select>
          </div>
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search ID, Name..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" class="secondary" @click="importCsv"><i class="fa-solid fa-file-csv"></i> Import CSV</button>
            <button type="button" @click="addEmployee"><i class="fa-solid fa-plus"></i> Add Employee</button>
          </div>
        </div>
        <!-- Employee Overview Dashboard -->
        <div v-if="!isFetchingAllEmployees && !allEmployeesError && allEmployees.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Employee Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column number-display-item">
              <div class="number-display">
                <span class="number">{{ totalEmployees }}</span>
                <span class="label">Total Employees</span>
              </div>
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeesByDepartmentChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeesByDesignationChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeesByStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeesByGenderChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeesByEmploymentTypeChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeesByBranchChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeesByGradeChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="employeesByDepartmentAndDesignationChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="employeesByGradeAndDesignationChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="employeesByBranchAndDesignationChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingAllEmployees" class="form-section shadow-border">
          <p style="text-align: center;">Loading employee overview...</p>
        </div>
        <div v-else-if="allEmployeesError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading employee overview: {{ allEmployeesError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Employee ID</th>
              <th>Full Name</th>
              <th>Designation</th>
              <th>Department</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetching">
              <tr>
                <td colspan="6" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="error && error.name !== 'AbortError'">
              <tr>
                <td colspan="6" style="text-align: center; color: red;">Error loading employees: {{ error.message }}</td>
              </tr>
            </template>
            <template v-else-if="!employees || employees.length === 0">
              <tr>
                <td colspan="6" style="text-align: center;">No employees found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="employee in employees" :key="employee.name">
                <td>
                  <router-link :to="{ name: 'employee-profile', params: { id: employee.name } }">{{ employee.name }}</router-link>
                </td> <!-- Using employee.name for Employee ID -->
                <td>{{ employee.employee_name }}</td>
                <td>
                  <router-link :to="{ name: 'position-details', params: { name: employee.designation } }">{{ employee.designation }}</router-link>
                </td>
                <td>
                  <router-link :to="{ name: 'department-details', params: { name: employee.department } }">{{ employee.department }}</router-link>
                </td>
                <td>{{ employee.status }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'employee-profile', params: { id: employee.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
        <!-- Pagination -->
        <div class="pagination">
          <span class="disabled shadow-border">«</span>
          <span class="current shadow-border">1</span>
          <a href="#" class="shadow-border">2</a>
          <a href="#" class="shadow-border">3</a>
          <a href="#" class="shadow-border">»</a>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <router-link to="/employee-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">All Employees</button>
        </router-link>
        <router-link to="/department-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Departments</button>
        </router-link>
        <router-link to="/position-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Positions</button>
        </router-link>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="1" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import TabSection from '../components/TabSection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();

const goToDepartmentList = () => {
  router.push({ name: 'department-list' });
};
const goToPositionList = () => {
  router.push({ name: 'position-list' });
};

const selectedDepartment = ref('');
const selectedPosition = ref('');
const selectedStatus = ref('');
const searchQuery = ref('');

const departments = ref([]);
const positions = ref([]);

const { data: departmentsData, execute: fetchDepartments } = useFrappeFetch('/api/resource/Department?fields=["name"]', { immediate: false });
const { data: positionsData, execute: fetchPositions } = useFrappeFetch('/api/resource/Position?fields=["name"]', { immediate: false });

const employees = ref([]);

const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Employee?fields=["name","employee_name","designation","department","status"]`;
    const filters = [];
    if (selectedDepartment.value) {
      filters.push(`["department", "=", "${selectedDepartment.value}"]`);
    }
    if (selectedPosition.value) {
      filters.push(`["designation", "=", "${selectedPosition.value}"]`);
    }
    if (selectedStatus.value) {
      filters.push(`["status", "=", "${selectedStatus.value}"]`);
    }
    if (searchQuery.value) {
      filters.push(`["employee_name", "like", "%${searchQuery.value}%"]`);
    }
    if (filters.length > 0) {
      url += `&filters=[${filters.join(',')}]`;
    }
    return url;
  }),
  {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
    immediate: false,
  }
);

const { data: allEmployeesData, error: allEmployeesError, isFetching: isFetchingAllEmployees, execute: fetchAllEmployees } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Employee?fields=["name","employee_name","department","status","designation", "gender", "employment_type", "branch", "grade"]&limit_page_length=1000`;
    const filters = [];
    if (selectedDepartment.value) {
      filters.push(`["department", "=", "${selectedDepartment.value}"]`);
    }
    if (selectedPosition.value) {
      filters.push(`["designation", "=", "${selectedPosition.value}"]`);
    }
    if (selectedStatus.value) {
      filters.push(`["status", "=", "${selectedStatus.value}"]`);
    }
    if (searchQuery.value) {
      filters.push(`["employee_name", "like", "%${searchQuery.value}%"]`);
    }
    if (filters.length > 0) {
      url += `&filters=[${filters.join(',')}]`;
    }
    return url;
  }),
  {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
    immediate: false,
  }
);

const allEmployees = ref([]);

const totalEmployees = computed(() => allEmployees.value.length);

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

const employeesByDepartmentChartData = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const department = employee.department || 'Unassigned';
    data[department] = (data[department] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const employeesByDepartmentChartOptions = computed(() => {
  return getPieChartOptions(
    'Employees by Department',
    employeesByDepartmentChartData.value,
    'name',
    'value'
  );
});

const employeesByDesignationChartData = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const designation = employee.designation || 'Unassigned';
    data[designation] = (data[designation] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const employeesByDesignationChartOptions = computed(() => {
  return getPieChartOptions(
    'Employees by Designation',
    employeesByDesignationChartData.value,
    'name',
    'value'
  );
});

const employeesByStatusChartData = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const status = employee.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const employeesByStatusChartOptions = computed(() => {
  return getPieChartOptions(
    'Employees by Status',
    employeesByStatusChartData.value,
    'name',
    'value'
  );
});

const employeesByGenderChartData = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const gender = employee.gender || 'Unknown';
    data[gender] = (data[gender] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const employeesByGenderChartOptions = computed(() => {
  return getPieChartOptions(
    'Employees by Gender',
    employeesByGenderChartData.value,
    'name',
    'value'
  );
});

const employeesByEmploymentTypeChartData = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const employmentType = employee.employment_type || 'Unknown';
    data[employmentType] = (data[employmentType] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const employeesByEmploymentTypeChartOptions = computed(() => {
  return getPieChartOptions(
    'Employees by Employment Type',
    employeesByEmploymentTypeChartData.value,
    'name',
    'value'
  );
});

const employeesByBranchChartData = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const branch = employee.branch || 'Unknown';
    data[branch] = (data[branch] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const employeesByBranchChartOptions = computed(() => {
  return getPieChartOptions(
    'Employees by Branch',
    employeesByBranchChartData.value,
    'name',
    'value'
  );
});

const employeesByGradeChartData = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const grade = employee.grade || 'Unknown';
    data[grade] = (data[grade] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const employeesByGradeChartOptions = computed(() => {
  return getPieChartOptions(
    'Employees by Employee Grade',
    employeesByGradeChartData.value,
    'name',
    'value'
  );
});

const employeesByDepartmentAndDesignationChartOptions = computed(() => {
  const departments = [...new Set(allEmployees.value.map(e => e.department || 'Unassigned'))].sort();
  const designations = [...new Set(allEmployees.value.map(e => e.designation || 'Unassigned'))].sort();

  const dataMap = {};
  designations.forEach(designation => {
    dataMap[designation] = {};
    departments.forEach(department => {
      dataMap[designation][department] = allEmployees.value.filter(
        e => (e.designation || 'Unassigned') === designation && (e.department || 'Unassigned') === department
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
      data: designations.map(designation => dataMap[designation][department] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Department and Designation',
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
      data: designations,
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

const employeesByGradeAndDesignationChartOptions = computed(() => {
  const grades = [...new Set(allEmployees.value.map(e => e.grade || 'Unassigned'))].sort();
  const designations = [...new Set(allEmployees.value.map(e => e.designation || 'Unassigned'))].sort();

  const dataMap = {};
  grades.forEach(grade => {
    dataMap[grade] = {};
    designations.forEach(designation => {
      dataMap[grade][designation] = allEmployees.value.filter(
        e => (e.grade || 'Unassigned') === grade && (e.designation || 'Unassigned') === designation
      ).length;
    });
  });

  const series = grades.map(grade => {
    return {
      name: grade,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: designations.map(designation => dataMap[grade][designation] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Grade and Designation',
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
      data: grades,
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
      data: designations,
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

const employeesByBranchAndDesignationChartOptions = computed(() => {
  const branches = [...new Set(allEmployees.value.map(e => e.branch || 'Unassigned'))].sort();
  const designations = [...new Set(allEmployees.value.map(e => e.designation || 'Unassigned'))].sort();

  const dataMap = {};
  branches.forEach(branch => {
    dataMap[branch] = {};
    designations.forEach(designation => {
      dataMap[branch][designation] = allEmployees.value.filter(
        e => (e.branch || 'Unassigned') === branch && (e.designation || 'Unassigned') === designation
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
      data: designations.map(designation => dataMap[branch][designation] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Branch and Designation',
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
      data: designations,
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

const debounce = (func, delay) => {
  let timeout;
  return function(...args) {
    const context = this;
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(context, args), delay);
  };
};

const applyFiltersAndSearch = () => {
  execute(); // For the table data
  fetchAllEmployees(); // For the chart data
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

const importCsv = () => {
  alert('Import CSV functionality not yet implemented.');
};

const addEmployee = () => {
  router.push({ name: 'employee-profile', params: { id: 'new' } });
};

onMounted(() => {
  execute();
  fetchAllEmployees();
  fetchDepartments();
  fetchPositions();
});

watch(departmentsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    departments.value = newData;
  }
});

watch(positionsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    positions.value = newData;
  }
});

watch(data, (newData) => {
  if (newData && Array.isArray(newData)) {
    employees.value = newData;
    console.log("Employee List data updated:", employees.value);
  } else {
    employees.value = [];
    console.log("Employee List data is null or not an array.");
  }
}, { immediate: true });

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in EmployeeListView:", newError);
  }
});

watch(allEmployeesData, (newData) => {
  if (newData && Array.isArray(newData)) {
    allEmployees.value = newData;
    console.log("All Employees data updated for charts:", allEmployees.value);
  } else {
    allEmployees.value = [];
    console.log("All Employees data for charts is null or not an array.");
  }
}, { immediate: true });

watch(allEmployeesError, (newError) => {
  if (newError) {
    console.error("Error fetching all employees for charts:", newError);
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
  height: 250px; /* Ensure number display matches chart height */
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

/* General styling for dashboard items containing ECharts */
.dashboard-item .echarts-container {
  height: 450px; /* Default height for all charts */
  width: 100%;
}

/* For pie charts, enforce 16x9 aspect ratio */
.dashboard-item:not(.full-width-chart):not(.number-display-item) {
  position: relative;
  padding-bottom: 56.25%; /* 16:9 Aspect Ratio (9 / 16 * 100%) */
  height: auto; /* Allow height to be determined by content or explicit setting */
  overflow: hidden; /* Hide content that overflows the aspect ratio box */
  background-color: #f9f9f9;
  border: 1px solid #eee;
  border-radius: 8px;
}

/* Ensure ECharts container fills the aspect ratio box for aspect ratio items */
.dashboard-item:not(.full-width-chart):not(.number-display-item) .echarts-container {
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