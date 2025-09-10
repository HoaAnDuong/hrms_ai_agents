<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="izk92si" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="i8yvir5">Position List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Positions (Designations)..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button"><i class="fa-solid fa-plus"></i> Add Position</button>
          </div>
        </div>
        <!-- Position Overview Dashboard -->
        <div v-if="!isFetchingAllEmployees && !allEmployeesError && allEmployees.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Position Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalPositionsChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalEmployeesChartOptions"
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
          <p style="text-align: center;">Loading position overview...</p>
        </div>
        <div v-else-if="allEmployeesError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading position overview: {{ allEmployeesError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Position Name (Designation)</th>
              <th>Description</th>
              <th>Employee Count</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetching">
              <tr>
                <td colspan="4" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="error">
              <tr>
                <td colspan="4" style="text-align: center; color: red;">Error loading positions: {{ error.message }}</td>
              </tr>
            </template>
            <template v-else-if="!positions || positions.length === 0">
              <tr>
                <td colspan="4" style="text-align: center;">No positions found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="position in positions" :key="position.name">
                <td>
                  <router-link :to="{ name: 'position-details', params: { name: position.name } }">{{ position.name }}</router-link>
                </td>
                <td>{{ position.description }}</td>
                <td>{{ positionEmployeeCounts[position.name] || 0 }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'position-details', params: { name: position.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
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
    <TabSection :active_index="3" />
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

const positions = ref([]);
const searchQuery = ref('');

const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Designation?fields=["name","description"]&limit_page_length=1000`;
    const filters = [];
    if (searchQuery.value) {
      filters.push(`["name", "like", "%${searchQuery.value}%"]`);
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
    if (searchQuery.value) {
      filters.push(`["designation", "like", "%${searchQuery.value}%"]`);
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

const totalPositions = computed(() => positions.value.length);
const totalEmployees = computed(() => allEmployees.value.length);

const totalPositionsChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Positions',
      left: 'center',
      top: 'center',
      textStyle: {
        fontSize: 14,
        color: '#333'
      }
    },
    series: [
      {
        name: 'Total Positions',
        type: 'gauge',
        center: ['50%', '60%'],
        radius: '90%',
        startAngle: 200,
        endAngle: -20,
        min: 0,
        max: Math.max(totalPositions.value + 5, 10), // Ensure max is at least 10 or current total + 5
        splitNumber: 5,
        itemStyle: {
          color: '#58D9F9'
        },
        progress: {
          show: true,
          width: 15
        },
        pointer: {
          show: false
        },
        axisLine: {
          lineStyle: {
            width: 15
          }
        },
        axisTick: {
          distance: -20,
          splitNumber: 5,
          lineStyle: {
            width: 2,
            color: '#999'
          }
        },
        splitLine: {
          distance: -25,
          length: 15,
          lineStyle: {
            width: 3,
            color: '#999'
          }
        },
        axisLabel: {
          distance: 0,
          color: '#999',
          fontSize: 10
        },
        anchor: {
          show: false
        },
        title: {
          show: false
        },
        detail: {
          valueAnimation: true,
          width: '60%',
          lineHeight: 40,
          borderRadius: 8,
          offsetCenter: [0, '35%'],
          fontSize: 20,
          fontWeight: 'bolder',
          formatter: '{value}',
          color: 'inherit'
        },
        data: [
          {
            value: totalPositions.value
          }
        ]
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
        name: 'Total Employees',
        type: 'gauge',
        center: ['50%', '60%'],
        radius: '90%',
        startAngle: 200,
        endAngle: -20,
        min: 0,
        max: Math.max(totalEmployees.value + 5, 10), // Ensure max is at least 10 or current total + 5
        splitNumber: 5,
        itemStyle: {
          color: '#58D9F9'
        },
        progress: {
          show: true,
          width: 15
        },
        pointer: {
          show: false
        },
        axisLine: {
          lineStyle: {
            width: 15
          }
        },
        axisTick: {
          distance: -20,
          splitNumber: 5,
          lineStyle: {
            width: 2,
            color: '#999'
          }
        },
        splitLine: {
          distance: -25,
          length: 15,
          lineStyle: {
            width: 3,
            color: '#999'
          }
        },
        axisLabel: {
          distance: 0,
          color: '#999',
          fontSize: 10
        },
        anchor: {
          show: false
        },
        title: {
          show: false
        },
        detail: {
          valueAnimation: true,
          width: '60%',
          lineHeight: 40,
          borderRadius: 8,
          offsetCenter: [0, '35%'],
          fontSize: 20,
          fontWeight: 'bolder',
          formatter: '{value}',
          color: 'inherit'
        },
        data: [
          {
            value: totalEmployees.value
          }
        ]
      }
    ]
  };
});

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

const positionEmployeeCounts = computed(() => {
  const counts = {};
  allEmployees.value.forEach(employee => {
    const designationName = employee.designation || 'Unassigned';
    counts[designationName] = (counts[designationName] || 0) + 1;
  });
  return counts;
});

const employeesByDesignationChartOptions = computed(() => {
  const data = {};
  allEmployees.value.forEach(employee => {
    const designation = employee.designation || 'Unassigned';
    data[designation] = (data[designation] || 0) + 1;
  });
  return getPieChartOptions(
    'Employees by Designation',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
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


const addPosition = () => {
  router.push({ name: 'position-details', params: { name: 'new' } });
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
const goToAppraisalList = () => {
  router.push({ name: 'appraisal-list' });
};
const goToAppraisalCycleList = () => {
  router.push({ name: 'appraisal-cycle-list' });
};
const goToGoalList = () => {
  router.push({ name: 'goal-list' });
};
const goToKRAList = () => {
  router.push({ name: 'kra-list' });
};
const goToAppraisalTemplateList = () => {
  router.push({ name: 'appraisal-template-list' });
};
const goToEmployeePerformanceFeedbackList = () => {
  router.push({ name: 'employee-performance-feedback-list' });
};
const goToStaffingPlanList = () => {
  router.push({ name: 'staffing-plan-list' });
};
const goToJobRequisitionList = () => {
  router.push({ name: 'job-requisition-list' });
};
const goToJobApplicantList = () => {
  router.push({ name: 'job-applicant-list' });
};
const goToInterviewTypeList = () => {
  router.push({ name: 'interview-type-list' });
};
const goToInterviewRoundList = () => {
  router.push({ name: 'interview-round-list' });
};
const goToInterviewFeedbackList = () => {
  router.push({ name: 'interview-feedback-list' });
};
const goToJobOfferList = () => {
  router.push({ name: 'job-offer-list' });
};
const goToAppointmentLetterList = () => {
  router.push({ name: 'appointment-letter-list' });
};
const goToEmployeeReferralList = () => {
  router.push({ name: 'employee-referral-list' });
};
const goToResignationList = () => {
  router.push({ name: 'resignation-list' });
};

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

onMounted(() => {
  debouncedApplyFiltersAndSearch();
});

watch(data, (newData) => {
  if (newData && Array.isArray(newData)) {
    positions.value = newData;
    console.log("Position List data updated:", positions.value);
  } else {
    positions.value = [];
    console.log("Position List data is null or not an array.");
  }
}, { immediate: true });

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in PositionListView:", newError);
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

watch(searchQuery, () => {
  debouncedApplyFiltersAndSearch();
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