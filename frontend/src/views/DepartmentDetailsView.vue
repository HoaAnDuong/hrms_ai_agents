<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader />
      <div id="i78t9j" class="middle-content"> <!-- Scroll wrapper -->
        <h1 id="iaqhhg">HR Management</h1>
        <h2 id="i5fenh">Department Details (Add/Edit)</h2>
        <!-- Department Form -->
        <div class="department-form">
          <!-- Department Details -->
          <div id="i2if0h" class="form-section shadow-border">
            <h3><i class="fa-solid fa-sitemap"></i> Department Information</h3>
            <div id="iaaohu" class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="department_name">Department Name</label>
                <input type="text" id="department_name" name="department_name" v-model="departmentDetails.name" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="head_of_department" id="i2wagd">Head of Department</label>
                <select id="head_of_department" name="head_of_department" v-model="departmentDetails.head_of_department" class="shadow-border">
                  <option v-for="employee in employeeList" :key="employee.name" :value="employee.name">{{ employee.employee_name }}</option>
                </select>
              </div>
              <div id="ihknx3" class="form-group gjs-grid-column"> <!-- Span across columns -->
                <label for="description">Description</label>
                <textarea id="description" name="description" v-model="departmentDetails.description" class="shadow-border"></textarea>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="parent_department">Parent Department</label>
                <select id="parent_department" name="parent_department" v-model="departmentDetails.parent_department" class="shadow-border">
                  <option v-for="dept in parentDepartmentList" :key="dept.name" :value="dept.name">{{ dept.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="company">Company</label>
                <select id="company" name="company" v-model="departmentDetails.company" class="shadow-border">
                  <option v-for="comp in companyList" :key="comp.name" :value="comp.name">{{ comp.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <input type="checkbox" id="is_group" name="is_group" v-model="departmentDetails.is_group"/>
                <label for="is_group">Is Group</label>
              </div>
              <div class="form-group gjs-grid-column">
                <input type="checkbox" id="disabled" name="disabled" v-model="departmentDetails.disabled"/>
                <label for="disabled">Disabled</label>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="lft">Left (lft)</label>
                <input type="number" id="lft" name="lft" v-model="departmentDetails.lft" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="rgt">Right (rgt)</label>
                <input type="number" id="rgt" name="rgt" v-model="departmentDetails.rgt" class="shadow-border"/>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="old_parent">Old Parent</label>
                <input type="text" id="old_parent" name="old_parent" v-model="departmentDetails.old_parent" class="shadow-border"/>
              </div>
            </div>
          </div>
          <!-- Payroll and Leave Information -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-money-check-alt"></i> Payroll & Leave Information</h3>
            <div class="form-grid gjs-grid-row">
              <div class="form-group gjs-grid-column">
                <label for="payroll_cost_center">Payroll Cost Center</label>
                <select id="payroll_cost_center" name="payroll_cost_center" v-model="departmentDetails.payroll_cost_center" class="shadow-border">
                  <option v-for="costCenter in costCenterList" :key="costCenter.name" :value="costCenter.name">{{ costCenter.name }}</option>
                </select>
              </div>
              <div class="form-group gjs-grid-column">
                <label for="leave_block_list">Leave Block List</label>
                <select id="leave_block_list" name="leave_block_list" v-model="departmentDetails.leave_block_list" class="shadow-border">
                  <option v-for="leaveBlock in leaveBlockList" :key="leaveBlock.name" :value="leaveBlock.name">{{ leaveBlock.name }}</option>
                </select>
              </div>
            </div>
          </div>
          <!-- Approvers Tables - Placeholder for now -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-user-check"></i> Approvers</h3>
            <div class="table-section shadow-border">
              <h4>Shift Request Approvers</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Approver</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!departmentDetails.shift_request_approvers || departmentDetails.shift_request_approvers.length === 0">
                    <td colspan="2" style="text-align: center;">No shift request approvers found.</td>
                  </tr>
                  <tr v-for="(approver, index) in departmentDetails.shift_request_approvers" :key="approver.name || index">
                    <td>
                      <select v-model="approver.approver" class="shadow-border">
                        <option v-for="user in users" :key="user.name" :value="user.name">{{ user.full_name || user.name }}</option>
                      </select>
                    </td>
                    <td><button type="button" class="danger-small" @click="deleteShiftRequestApproverRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addShiftRequestApproverRow"><i class="fa-solid fa-plus"></i> Add Shift Request Approver</button>
            </div>
            <div class="table-section shadow-border">
              <h4>Leave Approvers</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Approver</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!departmentDetails.leave_approvers || departmentDetails.leave_approvers.length === 0">
                    <td colspan="2" style="text-align: center;">No leave approvers found.</td>
                  </tr>
                  <tr v-for="(approver, index) in departmentDetails.leave_approvers" :key="approver.name || index">
                    <td>
                      <select v-model="approver.approver" class="shadow-border">
                        <option v-for="user in users" :key="user.name" :value="user.name">{{ user.full_name || user.name }}</option>
                      </select>
                    </td>
                    <td><button type="button" class="danger-small" @click="deleteLeaveApproverRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addLeaveApproverRow"><i class="fa-solid fa-plus"></i> Add Leave Approver</button>
            </div>
            <div class="table-section shadow-border">
              <h4>Expense Approvers</h4>
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Approver</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="!departmentDetails.expense_approvers || departmentDetails.expense_approvers.length === 0">
                    <td colspan="2" style="text-align: center;">No expense approvers found.</td>
                  </tr>
                  <tr v-for="(approver, index) in departmentDetails.expense_approvers" :key="approver.name || index">
                    <td>
                      <select v-model="approver.approver" class="shadow-border">
                        <option v-for="user in users" :key="user.name" :value="user.name">{{ user.full_name || user.name }}</option>
                      </select>
                    </td>
                    <td><button type="button" class="danger-small" @click="deleteExpenseApproverRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                  </tr>
                </tbody>
              </table>
              <button type="button" class="primary-small" @click="addExpenseApproverRow"><i class="fa-solid fa-plus"></i> Add Expense Approver</button>
            </div>
          </div>
          <!-- Department Overview Dashboard -->
          <div v-if="!isFetchingDepartmentEmployees && !departmentEmployeesError" class="form-section shadow-border">
            <h3><i class="fa-solid fa-chart-bar"></i> Department Overview Dashboard</h3>
            <div class="dashboard-grid gjs-grid-row">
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
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="employeesByDesignationAndGradeChartOptions"
                />
              </div>
              <div class="dashboard-item gjs-grid-column full-width-chart">
                <EChartsWrapper
                  :options="employeesByDesignationAndBranchChartOptions"
                />
              </div>
            </div>
          </div>
          <div v-else-if="isFetchingDepartmentEmployees" class="form-section shadow-border">
            <p style="text-align: center;">Loading department overview...</p>
          </div>
          <div v-else-if="departmentEmployeesError" class="form-section shadow-border">
            <p style="text-align: center; color: red;">Error loading department overview: {{ departmentEmployeesError.message }}</p>
          </div>
          <!-- Employee List Section -->
          <div id="ilylk8" class="form-section employee-list-section shadow-border">
            <h4><i class="fa-solid fa-users"></i> Employees in Department</h4> <!-- Corrected icon -->
            <div class="employee-list-actions">
              <button type="button" @click="addEmployeeToDepartment"><i class="fa-solid fa-user-plus"></i> Add Employee to Department</button>
            </div>
            <table class="data-table shadow-border">
              <thead>
                <tr>
                  <th id="itm5s1">Employee ID</th>
                  <th>Full Name</th>
                  <th>Designation</th>
                  <th>Grade</th>
                  <th>Branch</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="employee in departmentEmployees" :key="employee.name">
                  
                  <td>
                    <router-link :to="{ name: 'employee-profile', params: { id: employee.name } }">{{ employee.name }}</router-link>
                  </td>
                  <td>{{ employee.employee_name }}</td>
                  <td>
                    <router-link :to="{ name: 'position-details', params: { name: employee.designation } }">{{ employee.designation }}</router-link>
                  </td>
                  <td>{{ employee.grade || 'N/A' }}</td>
                  <td>{{ employee.branch || 'N/A' }}</td>
                  <td class="actions">
                    <a href="#" title="Remove from Department" class="delete"><i class="fa-solid fa-user-minus"></i></a>
                  </td>
                </tr>
                <tr v-if="!departmentEmployees || departmentEmployees.length === 0">
                  <td colspan="5" style="text-align: center;">No employees found in this department.</td>
                </tr>
              </tbody>
            </table>
          </div>
          <!-- Form Actions -->
          <div class="form-actions gjs-grid-row">
            <button type="button" class="danger" @click="deleteDepartment"><i class="fa-solid fa-trash"></i> Delete Department</button>
            <button type="button" class="secondary" @click="cancelEdit"><i class="fa-solid fa-times"></i> Cancel</button>
            <button type="button" class="primary" @click="saveDepartment"><i class="fa-solid fa-save"></i> Save</button>
            <button type="button" class="secondary" @click="goBackToList"><i class="fa-solid fa-arrow-left"></i> Back to List</button>
          </div>
        </div>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div id="iynm7a" class="bottom-nav">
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
import { useFetch } from '@vueuse/core';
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

const departmentDetails = ref({
  name: '',
  head_of_department: '',
  description: '',
  parent_department: '',
  company: '',
  is_group: 0,
  disabled: 0,
  payroll_cost_center: '',
  leave_block_list: '',
  shift_request_approvers: [],
  leave_approvers: [],
  expense_approvers: [],
  lft: null,
  rgt: null,
  old_parent: '',
});

const route = useRoute();
const departmentName = ref(route.params.name); // Assuming route parameter is 'name'
const router = useRouter();

const handleFetchError = (ctx, fetchName) => {
  if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
    console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
    return undefined;
  }
  console.error(`Error fetching ${fetchName}:`, ctx.error);
  return ctx;
};

const { data: departmentDetailsData, error: departmentDetailsError, isFetching: isFetchingDepartmentDetails, execute: fetchDepartmentDetails } = useFrappeFetch(() => departmentName.value ? `/api/resource/Department/${departmentName.value}?fields=["*"]` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
  onFetchError: (ctx) => handleFetchError(ctx, 'department details'),
});

const { data: employeeListData, error: employeeListError, isFetching: isFetchingEmployeeList, execute: fetchEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'employee list'),
});

const { data: companyListData, error: companyListError, isFetching: isFetchingCompanyList, execute: fetchCompanyList } = useFrappeFetch('/api/resource/Company?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'company list'),
});

const { data: costCenterListData, error: costCenterListError, isFetching: isFetchingCostCenterList, execute: fetchCostCenterList } = useFrappeFetch('/api/resource/Cost Center?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'cost center list'),
});

const { data: leaveBlockListData, error: leaveBlockListError, isFetching: isFetchingLeaveBlockList, execute: fetchLeaveBlockList } = useFrappeFetch('/api/resource/Leave Block List?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'leave block list'),
});

const { data: departmentListForParentData, error: departmentListForParentError, isFetching: isFetchingDepartmentListForParent, execute: fetchDepartmentListForParent } = useFrappeFetch('/api/resource/Department?fields=["name"]&limit_page_length=1000', {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  onFetchError: (ctx) => handleFetchError(ctx, 'parent department list'),
});


const { data: departmentEmployeesData, error: departmentEmployeesError, isFetching: isFetchingDepartmentEmployees, execute: fetchDepartmentEmployees } = useFrappeFetch(() => `/api/resource/Employee?fields=["name","employee_name","designation","status","grade","branch"]&filters=[["department","=",${JSON.stringify(departmentName.value)}]]&limit_page_length=1000`, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false, // Don't fetch immediately, wait for departmentName
});

// Fetch data when component is mounted or route param changes
onMounted(() => {
  fetchData();
});

const employeeList = ref([]);
const departmentEmployees = ref([]);
const companyList = ref([]);
const costCenterList = ref([]);
const leaveBlockList = ref([]);
const parentDepartmentList = ref([]);
const users = ref([]); // For approver dropdowns

watch(() => route.params.name, (newName) => {
  departmentName.value = newName;
  fetchData();
});


const employeeCount = computed(() => departmentEmployees.value.length);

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

const employeesByDesignationChartOptions = computed(() => {
  const data = {};
  departmentEmployees.value.forEach(employee => {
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

const employeesByStatusChartOptions = computed(() => {
  const data = {};
  departmentEmployees.value.forEach(employee => {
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

const employeesByDesignationAndGradeChartOptions = computed(() => {
  const grades = [...new Set(departmentEmployees.value.map(e => e.grade || 'Unassigned'))].sort();
  const designations = [...new Set(departmentEmployees.value.map(e => e.designation || 'Unassigned'))].sort();

  const dataMap = {};
  grades.forEach(grade => {
    dataMap[grade] = {};
    designations.forEach(designation => {
      dataMap[grade][designation] = departmentEmployees.value.filter(
        e => (e.grade || 'Unassigned') === grade && (e.designation || 'Unassigned') === designation
      ).length;
    });
  });

  const series = designations.map(designation => {
    return {
      name: designation,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: grades.map(grade => dataMap[grade][designation] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Designation and Grade',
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

const employeesByDesignationAndBranchChartOptions = computed(() => {
  const branches = [...new Set(departmentEmployees.value.map(e => e.branch || 'Unassigned'))].sort();
  const designations = [...new Set(departmentEmployees.value.map(e => e.designation || 'Unassigned'))].sort();

  const dataMap = {};
  designations.forEach(designation => {
    dataMap[designation] = {};
    branches.forEach(branch => {
      dataMap[designation][branch] = departmentEmployees.value.filter(
        e => (e.designation || 'Unassigned') === designation && (e.branch || 'Unassigned') === branch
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
      data: designations.map(designation => dataMap[designation][branch] || 0)
    };
  });

  return {
    title: {
      text: 'Employees by Designation and Branch',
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

const saveDepartmentData = ref(null);
const saveDepartmentError = ref(null);
const isSavingDepartment = ref(false);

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

    if (departmentName.value) {
      // Existing document: fetch full details
      await fetchDepartmentDetails();
      console.log("Department Details fetched:", departmentDetailsData.value);
      await fetchDepartmentEmployees();
      console.log("Department Employees fetched:", departmentEmployeesData.value);
    } else {
      // New document: reset to default empty state
      departmentDetails.value = {
        name: '',
        head_of_department: '',
        description: '',
        parent_department: '',
        company: '',
        is_group: 0,
        disabled: 0,
        payroll_cost_center: '',
        leave_block_list: '',
        shift_request_approver: [],
        leave_approvers: [],
        expense_approvers: [],
        lft: null,
        rgt: null,
        old_parent: '',
      };
    }

    // After fetching (or resetting for new), apply initialData from query if present
    // This ensures query data overrides or initializes fields as intended, without clearing others.
    if (parsedInitialData) {
      for (const key in parsedInitialData) {
        if (Object.prototype.hasOwnProperty.call(parsedInitialData, key)) {
          departmentDetails.value[key] = parsedInitialData[key];
        }
      }
      console.log("Department Details updated with query data:", departmentDetails.value);
    }
    
    // Always fetch lists regardless of initial data or existing document
    await fetchEmployeeList();
    console.log("Employee List fetched:", employeeListData.value);
    await fetchCompanyList();
    console.log("Company List fetched:", companyListData.value);
    await fetchCostCenterList();
    console.log("Cost Center List fetched:", costCenterListData.value);
    await fetchLeaveBlockList();
    console.log("Leave Block List fetched:", leaveBlockListData.value);
    await fetchDepartmentListForParent();
    console.log("Parent Department List fetched:", departmentListForParentData.value);
  } catch (error) {
    console.error("Error fetching data in DepartmentDetailsView:", error);
  }
};

const saveDepartment = async () => {
  if (!departmentDetails.value.name) {
    alert("Department Name is required.");
    return;
  }

  isSavingDepartment.value = true;
  saveDepartmentError.value = null;

  try {
    const url = departmentName.value
      ? `/api/resource/Department/${departmentName.value}`
      : `/api/resource/Department`;
    const method = departmentName.value ? 'PUT' : 'POST';
    const bodyContent = JSON.stringify(departmentDetails.value);

    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    console.log(`Sending ${method} request to ${url} with body:`, departmentDetails.value);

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
    saveDepartmentData.value = data;
    console.log("Department saved successfully:", data);

    // Reload the page after successful save
    window.location.reload();

  } catch (error) {
    saveDepartmentError.value = error;
    console.error("Error saving department:", error);
    alert("Error saving department: " + error.message);
  } finally {
    isSavingDepartment.value = false;
  }
};

const deleteDepartment = async () => {
  if (!departmentName.value) {
    alert("Cannot delete a department that has not been saved.");
    return;
  }

  if (!confirm(`Are you sure you want to delete department "${departmentDetails.value.name}"?`)) {
    return;
  }

  try {
    const url = `/api/resource/Department/${departmentName.value}`;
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

    console.log("Department deleted successfully.");
    router.push({ name: 'department-list' }); // Navigate back to the list page

  } catch (error) {
    console.error("Error deleting department:", error);
    alert("Error deleting department: " + error.message);
  }
};

const cancelEdit = () => {
  window.location.reload(); // Reload the page on cancel
};

const goBackToList = () => {
  router.push({ name: 'department-list' });
};

watch(departmentDetailsData, (newData) => {
  if (newData) {
    // Merge newData into departmentDetails.value instead of overwriting
    Object.assign(departmentDetails.value, newData);
    console.log("Department Details data updated from API:", departmentDetails.value);
  } else {
    console.log("Department Details data from API is null or empty, departmentDetails remains as initialized.");
    // Do not clear departmentDetails.value here, as it might have been pre-filled by initialData
  }
}, { immediate: true });


const addShiftRequestApproverRow = () => {
  if (!departmentDetails.value.shift_request_approvers) {
    departmentDetails.value.shift_request_approvers = [];
  }
  departmentDetails.value.shift_request_approvers.push({
    approver: '',
    doctype: 'Department Approver',
    parentfield: 'shift_request_approvers',
    parenttype: 'Department',
    approver_type: 'Shift Request',
    idx: departmentDetails.value.shift_request_approvers.length + 1,
  });
};

const deleteShiftRequestApproverRow = (index) => {
  departmentDetails.value.shift_request_approvers.splice(index, 1);
};

const addLeaveApproverRow = () => {
  if (!departmentDetails.value.leave_approvers) {
    departmentDetails.value.leave_approvers = [];
  }
  departmentDetails.value.leave_approvers.push({
    approver: '',
    doctype: 'Department Approver',
    parentfield: 'leave_approvers',
    parenttype: 'Department',
    approver_type: 'Leave',
    idx: departmentDetails.value.leave_approvers.length + 1,
  });
};

const deleteLeaveApproverRow = (index) => {
  departmentDetails.value.leave_approvers.splice(index, 1);
};

const addExpenseApproverRow = () => {
  if (!departmentDetails.value.expense_approvers) {
    departmentDetails.value.expense_approvers = [];
  }
  departmentDetails.value.expense_approvers.push({
    approver: '',
    doctype: 'Department Approver',
    parentfield: 'expense_approvers',
    parenttype: 'Department',
    approver_type: 'Expense',
    idx: departmentDetails.value.expense_approvers.length + 1,
  });
};

const deleteExpenseApproverRow = (index) => {
  departmentDetails.value.expense_approvers.splice(index, 1);
};

const addEmployeeToDepartment = () => {
  router.push({
    name: 'employee-profile',
    query: {
      initialData: JSON.stringify({ department: departmentDetails.value.name })
    }
  });
};

watch(companyListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    companyList.value = newData;
    console.log("Company List data updated for dropdown:", companyList.value);
  } else {
    companyList.value = [];
    console.log("Company List data for dropdown is null or not an array.");
  }
}, { immediate: true });

watch(costCenterListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    costCenterList.value = newData;
    console.log("Cost Center List data updated for dropdown:", costCenterList.value);
  } else {
    costCenterList.value = [];
    console.log("Cost Center List data for dropdown is null or not an array.");
  }
}, { immediate: true });

watch(leaveBlockListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    leaveBlockList.value = newData;
    console.log("Leave Block List data updated for dropdown:", leaveBlockList.value);
  } else {
    leaveBlockList.value = [];
    console.log("Leave Block List data for dropdown is null or not an array.");
  }
}, { immediate: true });

watch(departmentListForParentData, (newData) => {
  if (newData && Array.isArray(newData)) {
    parentDepartmentList.value = newData;
    console.log("Parent Department List data updated for dropdown:", parentDepartmentList.value);
  } else {
    parentDepartmentList.value = [];
    console.log("Parent Department List data for dropdown is null or not an array.");
  }
}, { immediate: true });

watch(saveDepartmentData, (newData) => {
  if (newData) {
    console.log("Department saved successfully:", newData);
  }
});

watch(saveDepartmentError, (newError) => {
  if (newError) {
    console.error("Error saving department:", newError);
  }
});

watch(employeeListData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeList.value = newData;
  } else {
    employeeList.value = [];
  }
}, { immediate: true });

watch(departmentEmployeesData, (newData) => {
  if (newData && Array.isArray(newData)) {
    departmentEmployees.value = newData;
  } else {
    departmentEmployees.value = [];
  }
}, { immediate: true });

watch(departmentDetailsError, (newError) => {
  if (newError) {
    console.error("Error fetching department details:", newError);
  }
});

watch(employeeListError, (newError) => {
  if (newError) {
    console.error("Error fetching employee list:", newError);
  }
});

watch(departmentEmployeesError, (newError) => {
  if (newError) {
    console.error("Error fetching department employees:", newError);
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