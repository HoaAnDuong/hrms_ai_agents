<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Department List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Departments..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" @click="addDepartment"><i class="fa-solid fa-plus"></i> Add Department</button>
          </div>
        </div>
        <!-- Department Overview Dashboard -->
        <div v-if="!isFetchingAllEmployees && !allEmployeesError && allEmployees.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Department Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">

              <EChartsWrapper
                :options="totalDepartmentsChartOptions"
              />
            </div>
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
                :options="employeesByDesignationAndDepartmentChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="employeesByGradeAndDepartmentChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="employeesByBranchAndDepartmentChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingAllEmployees" class="form-section shadow-border">
          <p style="text-align: center;">Loading department overview...</p>
        </div>
        <div v-else-if="allEmployeesError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading department overview: {{ allEmployeesError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Department Name</th>
              <th>Employee Count</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetching">
              <tr>
                <td colspan="2" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="error">
              <tr>
                <td colspan="2" style="text-align: center; color: red;">Error loading departments: {{ error.message }}</td>
              </tr>
            </template>
            <template v-else-if="!departments || departments.length === 0">
              <tr>
                <td colspan="2" style="text-align: center;">No departments found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="department in departments" :key="department.name">
                <td>
                  <router-link :to="{ name: 'department-details', params: { name: department.name } }">{{ department.department_name || department.name }}</router-link>
                </td>
                <td>{{ departmentEmployeeCounts[department.name] || 0 }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'department-details', params: { name: department.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                  <a href="#" title="Delete" class="delete"><i class="fa-solid fa-trash"></i></a>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
        <!-- Pagination (Optional) -->
        <!--
        <div class="pagination">
          <span class="disabled">&laquo;</span>
          <span class="current">1</span>
          <a href="#">&raquo;</a>
        </div>
        -->
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button" class="active">Departments</button>
        <button type="button">Positions</button>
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
import { useRouter, useRoute } from 'vue-router';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const router = useRouter();
const route = useRoute();

const departments = ref([]);
const searchQuery = ref('');

const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Department?fields=["name","department_name"]&limit_page_length=100`;
    const filters = [];
    if (searchQuery.value) {
      filters.push(`["department_name", "like", "%${searchQuery.value}%"]`);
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

const { data: allEmployeesData, error: allEmployeesError, isFetching: isFetchingAllEmployees, execute: fetchAllEmployees } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name","department","status","designation", "gender", "employment_type", "branch", "grade"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false, // Explicitly set to false
});

const allEmployees = ref([]);

const totalDepartments = computed(() => departments.value.length);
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



const departmentEmployeeCounts = computed(() => {
  const counts = {};
  allEmployees.value.forEach(employee => {
    const departmentName = employee.department || 'Unassigned';
    counts[departmentName] = (counts[departmentName] || 0) + 1;
  });
  return counts;
});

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

const employeesByDesignationAndDepartmentChartOptions = computed(() => {
  const departments = [...new Set(allEmployees.value.map(e => e.department || 'Unassigned'))].sort();
  const designations = [...new Set(allEmployees.value.map(e => e.designation || 'Unassigned'))].sort();

  const dataMap = {};
  allEmployees.value.forEach(employee => {
    const department = employee.department || 'Unassigned';
    const designation = employee.designation || 'Unassigned';
    if (!dataMap[designation]) {
      dataMap[designation] = {};
    }
    dataMap[designation][department] = (dataMap[designation][department] || 0) + 1;
  });

  const series = designations.map(designation => {
    return {
      name: designation,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: departments.map(department => dataMap[designation][department] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Designation and Department',
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: function (params) {
        return params.name + '<br/>' + params.marker + params.seriesName + ': ' + params.value;
      }
    },
    legend: {
      data: designations,
      bottom: '0%',
      left: 'center',
      type: 'scroll',
      orient: 'horizontal',
      width: '80%'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '20%', // Adjust bottom to make space for legend
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: departments,
      axisLabel: {
        rotate: 45, // Rotate labels if they overlap
        interval: 0 // Show all labels
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Employees'
    },
    series: series
  };
});

const employeesByGradeAndDepartmentChartOptions = computed(() => {
  const departments = [...new Set(allEmployees.value.map(e => e.department || 'Unassigned'))].sort();
  const grades = [...new Set(allEmployees.value.map(e => e.grade || 'Unassigned'))].sort();

  const dataMap = {};
  allEmployees.value.forEach(employee => {
    const department = employee.department || 'Unassigned';
    const grade = employee.grade || 'Unassigned';
    if (!dataMap[grade]) {
      dataMap[grade] = {};
    }
    dataMap[grade][department] = (dataMap[grade][department] || 0) + 1;
  });

  const series = grades.map(grade => {
    return {
      name: grade,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: departments.map(department => dataMap[grade][department] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Grade and Department',
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: function (params) {
        return params.name + '<br/>' + params.marker + params.seriesName + ': ' + params.value;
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

const employeesByBranchAndDepartmentChartOptions = computed(() => {
  const departments = [...new Set(allEmployees.value.map(e => e.department || 'Unassigned'))].sort();
  const branches = [...new Set(allEmployees.value.map(e => e.branch || 'Unassigned'))].sort();

  const dataMap = {};
  allEmployees.value.forEach(employee => {
    const department = employee.department || 'Unassigned';
    const branch = employee.branch || 'Unassigned';
    if (!dataMap[branch]) {
      dataMap[branch] = {};
    }
    dataMap[branch][department] = (dataMap[branch][department] || 0) + 1;
  });

  const series = branches.map(branch => {
    return {
      name: branch,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: departments.map(department => dataMap[branch][department] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Branch and Department',
      left: 'center',
      top: '10%',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: function (params) {
        return params.name + '<br/>' + params.marker + params.seriesName + ': ' + params.value;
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

const addDepartment = () => {
  router.push({ name: 'department-details', params: { name: 'new' } });
};

const goToEmployeeList = () => {
  router.push({ name: 'employee-list' });
};
const goToDepartmentList = () => {
  router.push({ name: 'department-list' });
};
const goToPositionList = () => {
  router.push({ name: 'position-list' });
};

onMounted(() => {
  applyFiltersAndSearch();
});

// Watch for changes in the fetched data and update the departments ref
watch(data, (newData) => {
  // Assuming newData is the array directly based on your console output
  console.log(newData);
  if (newData && Array.isArray(newData)) {
    departments.value = newData;
    console.log("Department List data updated:", departments.value);
  } else {
    departments.value = [];
    console.log("Department List data is null or not an array.");
  }
}, { immediate: true });

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in DepartmentListView:", newError);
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

const totalDepartmentsChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Departments',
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
            value: totalDepartments.value,
            name: 'Departments',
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
        },
        max: Math.max(totalDepartments.value + 5, 10) // Ensure max is at least 10 or current total + 5
      }
    ]
  };
});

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
            value: totalEmployees.value,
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
        },
        max: Math.max(totalEmployees.value + 5, 10) // Ensure max is at least 10 or current total + 5
      }
    ]
  };
});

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