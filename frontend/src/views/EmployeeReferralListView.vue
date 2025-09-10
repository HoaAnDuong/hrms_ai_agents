<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Employee Referral List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Employee Referrals..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" @click="goToEmployeeReferralForm"><i class="fa-solid fa-plus"></i> Add Employee Referral</button>
          </div>
        </div>
        <!-- Employee Referral Overview Dashboard -->
        <div v-if="!isFetchingEmployeeReferrals && !employeeReferralsError && employeeReferrals.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Employee Referral Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="totalEmployeeReferralsChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeeReferralStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="employeeReferralDesignationChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="referralBonusStatusChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingEmployeeReferrals" class="form-section shadow-border">
          <p style="text-align: center;">Loading employee referral overview...</p>
        </div>
        <div v-else-if="employeeReferralsError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading employee referral overview: {{ employeeReferralsError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Full Name</th>
              <th>Date</th>
              <th>Status</th>
              <th>For Designation</th>
              <th>Referrer</th>
              <th>Referral Payment Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetchingEmployeeReferrals">
              <tr>
                <td colspan="7" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="employeeReferralsError">
              <tr>
                <td colspan="7" style="text-align: center; color: red;">Error loading employee referrals: {{ employeeReferralsError.message }}</td>
              </tr>
            </template>
            <template v-else-if="!employeeReferrals || employeeReferrals.length === 0">
              <tr>
                <td colspan="7" style="text-align: center;">No employee referrals found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="referral in employeeReferrals" :key="referral.name">
                <td>
                  <router-link :to="{ name: 'employee-referral-details', params: { name: referral.name } }">{{ referral.full_name }}</router-link>
                </td>
                <td>{{ referral.date }}</td>
                <td>{{ referral.status }}</td>
                <td>{{ referral.for_designation }}</td>
                <td>{{ referral.referrer_name }}</td>
                <td>{{ referral.referral_payment_status }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'employee-referral-details', params: { name: referral.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                  <a href="#" title="Delete" class="delete"><i class="fa-solid fa-trash"></i></a>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <button type="button">All Employees</button>
        <button type="button">Appointment Letters</button>
        <button type="button" class="active">Employee Referrals</button>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="22" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';

const employeeReferrals = ref([]);
const searchQuery = ref('');

const { data: employeeReferralsData, error: employeeReferralsError, isFetching: isFetchingEmployeeReferrals, execute: fetchEmployeeReferrals } = useFrappeFetch(
  computed(() => {
    let url = '/api/resource/Employee Referral?fields=["name","first_name","last_name","full_name","date","status","for_designation","referrer","referrer_name","is_applicable_for_referral_bonus","referral_payment_status"]&limit_page_length=100';
    if (searchQuery.value) {
      url += `&filters=[["full_name", "like", "%${searchQuery.value}%"]]`;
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

const totalEmployeeReferralsChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Employee Referrals',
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
            value: employeeReferrals.value.length,
            name: 'Employee Referrals',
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

const employeeReferralStatusChartOptions = computed(() => {
  const data = {};
  employeeReferrals.value.forEach(referral => {
    const status = referral.status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return getPieChartOptions(
    'Employee Referral Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const employeeReferralDesignationChartOptions = computed(() => {
  const data = {};
  employeeReferrals.value.forEach(referral => {
    const designation = referral.for_designation || 'Unassigned';
    data[designation] = (data[designation] || 0) + 1;
  });
  return getPieChartOptions(
    'Employee Referrals by Designation',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const referralBonusStatusChartOptions = computed(() => {
  const data = { 'Applicable - Paid': 0, 'Applicable - Unpaid': 0, 'Not Applicable': 0 };
  employeeReferrals.value.forEach(referral => {
    if (referral.is_applicable_for_referral_bonus) {
      if (referral.referral_payment_status === 'Paid') {
        data['Applicable - Paid']++;
      } else {
        data['Applicable - Unpaid']++;
      }
    } else {
      data['Not Applicable']++;
    }
  });
  return getPieChartOptions(
    'Referral Bonus Status',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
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
  fetchEmployeeReferrals();
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

const goToEmployeeReferralForm = () => {
  router.push({ name: 'employee-referral-form' });
};

const goToJobOpeningList = () => {
  router.push({ name: 'job-opening-list' });
};
const goToJobApplicantList = () => {
  router.push({ name: 'job-applicant-list' });
};
const goToInterviewList = () => {
  router.push({ name: 'interview-list' });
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

onMounted(() => {
  applyFiltersAndSearch();
});

watch(employeeReferralsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    employeeReferrals.value = newData;
    console.log("Employee Referral List data updated:", employeeReferrals.value);
  } else {
    employeeReferrals.value = [];
    console.log("Employee Referral List data is null or not an array.");
  }
}, { immediate: true });

watch(searchQuery, () => {
  debouncedApplyFiltersAndSearch();
});

watch(employeeReferralsError, (newError) => {
  if (newError) {
    console.error("Error fetching data in EmployeeReferralListView:", newError);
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