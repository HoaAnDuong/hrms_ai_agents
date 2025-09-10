<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div id="ivhhhh" class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="ikdkpn">Appointment Letter List</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Search Appointment Letters..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <router-link :to="{ name: 'appointment-letter-form' }" class="button primary"><i class="fa-solid fa-plus"></i> Add Appointment Letter</router-link>
          </div>
        </div>
        <!-- Appointment Letter Overview Dashboard -->
        <div v-if="!isFetching && !error && appointmentLetters.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Appointment Letter Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column number-display-item">
              <div class="number-display">
                <span class="number">{{ appointmentLetters.length }}</span>
                <span class="label">Total Appointment Letters</span>
              </div>
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="appointmentLettersByCompanyChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="appointmentLettersByApplicantChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="appointmentLettersByCompanyAndApplicantChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetching" class="form-section shadow-border">
          <p style="text-align: center;">Loading appointment letter overview...</p>
        </div>
        <div v-else-if="error" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading appointment letter overview: {{ error.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th>Job Applicant</th>
              <th>Applicant Name</th>
              <th>Company</th>
              <th>Appointment Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetching">
              <tr>
                <td colspan="5" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="error && error.name !== 'AbortError'">
              <tr>
                <td colspan="5" style="text-align: center; color: red;">Error loading appointment letters: {{ error.message }}</td>
              </tr>
            </template>
            <template v-else-if="!appointmentLetters || appointmentLetters.length === 0">
              <tr>
                <td colspan="5" style="text-align: center;">No appointment letters found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="letter in appointmentLetters" :key="letter.name">
                <td>
                  <router-link :to="{ name: 'appointment-letter-details', params: { name: letter.name } }">{{ letter.job_applicant }}</router-link>
                </td>
                <td>{{ letter.applicant_name }}</td>
                <td>{{ letter.company }}</td>
                <td>{{ letter.appointment_date }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'appointment-letter-details', params: { name: letter.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
                  <a href="#" title="Delete" class="delete" @click.prevent="deleteAppointmentLetter(letter.name)"><i class="fa-solid fa-trash"></i></a>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div> <!-- End middle-content -->
      <!-- Bottom Navigation -->
      <div class="bottom-nav">
        <router-link to="/job-opening-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Job Openings</button>
        </router-link>
        <router-link to="/job-applicant-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Job Applicants</button>
        </router-link>
        <router-link to="/interview-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Interviews</button>
        </router-link>
        <router-link to="/job-offer-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Job Offers</button>
        </router-link>
        <router-link to="/appointment-letter-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Appointment Letters</button>
        </router-link>
        <router-link to="/employee-referral-list" custom v-slot="{ navigate, href, isActive }">
          <button type="button" :class="{ active: isActive }" @click="navigate" :href="href">Employee Referrals</button>
        </router-link>
      </div>
    </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="21" />
  </div>
</template>

<script setup>
import ChatHistorySection from '../components/ChatHistorySection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();

const searchQuery = ref('');

const appointmentLetters = ref([]);

const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Appointment Letter?fields=["name","job_applicant","applicant_name","company","appointment_date"]&limit_page_length=1000`;
    const filters = [];
    if (searchQuery.value) {
      filters.push(`["applicant_name", "like", "%${searchQuery.value}%"]`);
      filters.push(`["job_applicant", "like", "%${searchQuery.value}%"]`);
      filters.push(`["company", "like", "%${searchQuery.value}%"]`);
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

const totalAppointmentLettersChartOptions = computed(() => {
  return {
    title: {
      text: 'Total Appointment Letters',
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
            value: appointmentLetters.value.length,
            name: 'Appointment Letters',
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

const appointmentLettersByCompanyChartOptions = computed(() => {
  const data = {};
  appointmentLetters.value.forEach(letter => {
    const company = letter.company || 'Unassigned';
    data[company] = (data[company] || 0) + 1;
  });
  return getPieChartOptions(
    'Appointment Letters by Company',
    Object.keys(data).map(key => ({ name: key, value: data[key] })),
    'name',
    'value'
  );
});

const appointmentLettersByApplicantChartOptions = computed(() => {
  const data = {};
  appointmentLetters.value.forEach(letter => {
    const applicant = letter.applicant_name || 'Unassigned';
    data[applicant] = (data[applicant] || 0) + 1;
  });

  const applicants = Object.keys(data).sort();
  const counts = applicants.map(applicant => data[applicant]);

  return {
    title: {
      text: 'Appointment Letters by Applicant',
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
      data: applicants,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Letters'
    },
    series: [
      {
        name: 'Letters',
        type: 'bar',
        data: counts,
        itemStyle: {
          color: '#5470C6'
        }
      }
    ]
  };
});

const appointmentLettersByCompanyAndApplicantChartOptions = computed(() => {
  const companies = [...new Set(appointmentLetters.value.map(e => e.company || 'Unknown'))].sort();
  const applicants = [...new Set(appointmentLetters.value.map(e => e.applicant_name || 'Unknown'))].sort();

  const dataMap = {};
  companies.forEach(company => {
    dataMap[company] = {};
    applicants.forEach(applicant => {
      dataMap[company][applicant] = appointmentLetters.value.filter(
        e => (e.company || 'Unknown') === company && (e.applicant_name || 'Unknown') === applicant
      ).length;
    });
  });

  const series = companies.map(company => {
    return {
      name: company,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: applicants.map(applicant => dataMap[company][applicant] || 0)
    };
  });

  return {
    title: {
      text: 'Appointment Letters by Company and Applicant',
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
      data: companies,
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
      data: applicants,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Letters'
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
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

const addAppointmentLetter = () => {
  router.push({ name: 'appointment-letter-form' });
};

const deleteAppointmentLetter = async (name) => {
  if (confirm(`Are you sure you want to delete Appointment Letter: ${name}?`)) {
    try {
      const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
      const headers = {
        'Accept': 'application/json',
        'Content-Type': 'application/json',
      };

      if (csrfToken) {
        headers['X-Frappe-CSRF-Token'] = csrfToken;
      }

      const response = await fetch(`/api/resource/Appointment Letter/${name}`, {
        method: 'DELETE',
        headers: headers,
      });

      if (!response.ok) {
        let errorData = await response.json();
        throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
      }

      alert(`Appointment Letter ${name} deleted successfully.`);
      applyFiltersAndSearch(); // Refresh the list
    } catch (err) {
      console.error("Error deleting appointment letter:", err);
      alert(`Error deleting appointment letter: ${err.message}`);
    }
  }
};

onMounted(() => {
  applyFiltersAndSearch();
});

watch(data, (newData) => {
  if (newData && Array.isArray(newData)) {
    appointmentLetters.value = newData;
    console.log("Appointment Letter List data updated:", appointmentLetters.value);
  } else {
    appointmentLetters.value = [];
    console.log("Appointment Letter List data is null or not an array.");
  }
}, { immediate: true });

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in AppointmentLetterListView:", newError);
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