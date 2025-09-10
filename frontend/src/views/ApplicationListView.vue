<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Standard History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <!-- Mobile Header (from application-list.html) -->
      <MobileHeader />
      <div id="i2m428p" class="middle-content"> <!-- Scroll wrapper -->
        <h1><i class="fa-solid fa-search"></i> Sàng lọc CV</h1>
        <div class="job-selection shadow-border">
          <label for="job-opening-select">Chọn Tin Tuyển dụng:</label>
          <select type="text" id="job-opening-select" class="shadow-border" v-model="selectedJobOpening" @change="applyFiltersAndSearch">
            <option value="">-- Chọn Tin Tuyển dụng --</option>
            <option v-for="job in jobOpenings" :key="job.name" :value="job.name">{{ job.title }} ({{ job.name }})</option>
          </select>
          <div id="isz9rtf" class="job-criteria" v-if="selectedJobOpeningCriteria">(Tiêu chí: {{ selectedJobOpeningCriteria }})</div>
        </div>
        <h2><i class="fa-solid fa-sitemap"></i> Danh sách Ứng viên</h2>
        <!-- Action Bar -->
        <div class="action-bar gjs-grid-row">
          <div class="filters gjs-grid-column">
            <select type="text" class="shadow-border" v-model="selectedScreenStatus" @change="applyFiltersAndSearch">
              <option value="">Tất cả</option>
              <option value="New">Mới</option>
              <option value="Under Review">Đang xem xét</option>
              <option value="Fit">Phù hợp</option>
              <option value="Unfit">Không phù hợp</option>
            </select>
          </div>
          <div class="search gjs-grid-column">
            <input type="text" placeholder="Tìm theo Tên ứng viên..." class="shadow-border" v-model="searchQuery" @input="debouncedApplyFiltersAndSearch"/>
          </div>
          <div class="buttons gjs-grid-column">
            <button type="button" class="success" @click="screenWithAI"><i class="fa-solid fa-robot"></i> Sàng lọc bằng AI</button>
            <button type="button" class="primary" @click="selectForInterview"><i class="fa-solid fa-check-circle"></i> Chọn phỏng vấn</button>
            <button type="button" class="secondary" @click="sendRejectionEmail"><i class="fa-solid fa-envelope"></i> Gửi email từ chối</button>
          </div>
        </div>
        <!-- Application Overview Dashboard -->
        <div v-if="!isFetchingAllApplications && !allApplicationsError && allApplications.length > 0" class="form-section shadow-border">
          <h3><i class="fa-solid fa-chart-bar"></i> Application Overview Dashboard</h3>
          <div class="dashboard-grid gjs-grid-row">
            <div class="dashboard-item gjs-grid-column number-display-item">
              <div class="number-display">
                <span class="number">{{ totalApplications }}</span>
                <span class="label">Total Applications</span>
              </div>
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="applicationsByStatusChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="applicationsBySourceChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column">
              <EChartsWrapper
                :options="applicationsByScoreChartOptions"
              />
            </div>
            <div class="dashboard-item gjs-grid-column full-width-chart">
              <EChartsWrapper
                :options="applicationsByStatusAndSourceChartOptions"
              />
            </div>
          </div>
        </div>
        <div v-else-if="isFetchingAllApplications" class="form-section shadow-border">
          <p style="text-align: center;">Loading application overview...</p>
        </div>
        <div v-else-if="allApplicationsError" class="form-section shadow-border">
          <p style="text-align: center; color: red;">Error loading application overview: {{ allApplicationsError.message }}</p>
        </div>
        <!-- Data Table -->
        <table class="data-table shadow-border">
          <thead>
            <tr>
              <th><input type="checkbox"/></th>
              <th>Tên ứng viên</th>
              <th>Ngày nộp</th>
              <th>Nguồn</th>
              <th>CV</th>
              <th>Trạng thái Sàng lọc</th>
              <th>Điểm/Xếp hạng (AI)</th>
              <th>Ghi chú/Nhận xét AI</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="isFetching">
              <tr>
                <td colspan="9" style="text-align: center;">Loading...</td>
              </tr>
            </template>
            <template v-else-if="error && error.name !== 'AbortError'">
              <tr>
                <td colspan="9" style="text-align: center; color: red;">Error loading applications: {{ error.message }}</td>
              </tr>
            </template>
            <template v-else-if="!applications || applications.length === 0">
              <tr>
                <td colspan="9" style="text-align: center;">No applications found.</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="application in applications" :key="application.name">
                <td><input type="checkbox"/></td>
                <td><router-link :to="{ name: 'application-details', params: { name: application.name } }">{{ application.applicant_name }}</router-link></td>
                <td>{{ formatDate(application.application_date) }}</td>
                <td>{{ application.source }}</td>
                <td><a :href="application.resume_url" target="_blank" v-if="application.resume_url"><i class="fa-solid fa-users"></i> Xem CV</a></td>
                <td><span :class="getStatusBadgeClass(application.screening_status)">{{ application.screening_status }}</span></td>
                <td>{{ application.ai_score || 'N/A' }}</td>
                <td>{{ application.ai_notes || 'Chưa sàng lọc' }}</td>
                <td class="actions">
                  <router-link :to="{ name: 'application-details', params: { name: application.name } }" title="View/Edit"><i class="fa-solid fa-edit"></i></router-link>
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
    <TabSection :active_index="8" />
  </div>
</template>

<script setup>
import ChatHistorySection from '@/components/ChatHistorySection.vue';
import TabSection from '@/components/TabSection.vue';
import MobileHeader from '../components/MobileHeader.vue';
import EChartsWrapper from '../components/EChartsWrapper.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, computed } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const selectedJobOpening = ref('');
const selectedScreenStatus = ref('');
const searchQuery = ref('');

const jobOpenings = ref([]);
const applications = ref([]);
const allApplications = ref([]);

const totalApplications = computed(() => allApplications.value.length);

const { data: jobOpeningsData, execute: fetchJobOpenings } = useFrappeFetch('/api/resource/Job Opening?fields=["name", "title", "criteria"]', { immediate: false });

const selectedJobOpeningCriteria = computed(() => {
  const job = jobOpenings.value.find(j => j.name === selectedJobOpening.value);
  return job ? job.criteria : '';
});

const { data, error, isFetching, execute } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Job Applicant?fields=["name","applicant_name","application_date","source","resume_url","screening_status","ai_score","ai_notes"]`;
    const filters = [];
    if (selectedJobOpening.value) {
      filters.push(`["job_opening", "=", "${selectedJobOpening.value}"]`);
    }
    if (selectedScreenStatus.value) {
      filters.push(`["screening_status", "=", "${selectedScreenStatus.value}"]`);
    }
    if (searchQuery.value) {
      filters.push(`["applicant_name", "like", "%${searchQuery.value}%"]`);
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

const { data: allApplicationsData, error: allApplicationsError, isFetching: isFetchingAllApplications, execute: fetchAllApplications } = useFrappeFetch(
  computed(() => {
    let url = `/api/resource/Job Applicant?fields=["name","screening_status","source","ai_score"]&limit_page_length=1000`;
    const filters = [];
    if (selectedJobOpening.value) {
      filters.push(`["job_opening", "=", "${selectedJobOpening.value}"]`);
    }
    if (selectedScreenStatus.value) {
      filters.push(`["screening_status", "=", "${selectedScreenStatus.value}"]`);
    }
    if (searchQuery.value) {
      filters.push(`["applicant_name", "like", "%${searchQuery.value}%"]`);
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

const getGaugeChartOptions = (title, value, max = 100) => {
  return {
    title: {
      text: title,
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
            value: value,
            name: title,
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
        max: max
      }
    ]
  };
};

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

const totalApplicationsChartOptions = computed(() => {
  return getGaugeChartOptions('Total Applications', totalApplications.value, Math.max(totalApplications.value, 10));
});

const applicationsByStatusChartData = computed(() => {
  const data = {};
  allApplications.value.forEach(app => {
    const status = app.screening_status || 'Unknown';
    data[status] = (data[status] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const applicationsByStatusChartOptions = computed(() => {
  return getPieChartOptions(
    'Applications by Status',
    applicationsByStatusChartData.value,
    'name',
    'value'
  );
});

const applicationsBySourceChartData = computed(() => {
  const data = {};
  allApplications.value.forEach(app => {
    const source = app.source || 'Unknown';
    data[source] = (data[source] || 0) + 1;
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const applicationsBySourceChartOptions = computed(() => {
  return getPieChartOptions(
    'Applications by Source',
    applicationsBySourceChartData.value,
    'name',
    'value'
  );
});

const applicationsByScoreChartData = computed(() => {
  const data = {
    '9-10': 0,
    '7-8': 0,
    '5-6': 0,
    '0-4': 0,
    'N/A': 0
  };
  allApplications.value.forEach(app => {
    const score = parseFloat(app.ai_score);
    if (isNaN(score)) {
      data['N/A']++;
    } else if (score >= 9) {
      data['9-10']++;
    } else if (score >= 7) {
      data['7-8']++;
    } else if (score >= 5) {
      data['5-6']++;
    } else {
      data['0-4']++;
    }
  });
  return Object.keys(data).map(key => ({
    name: key,
    value: data[key]
  }));
});

const applicationsByScoreChartOptions = computed(() => {
  return getPieChartOptions(
    'Applications by AI Score',
    applicationsByScoreChartData.value,
    'name',
    'value'
  );
});

const applicationsByStatusAndSourceChartOptions = computed(() => {
  const statuses = [...new Set(allApplications.value.map(e => e.screening_status || 'Unknown'))].sort();
  const sources = [...new Set(allApplications.value.map(e => e.source || 'Unknown'))].sort();

  const dataMap = {};
  statuses.forEach(status => {
    dataMap[status] = {};
    sources.forEach(source => {
      dataMap[status][source] = allApplications.value.filter(
        e => (e.screening_status || 'Unknown') === status && (e.source || 'Unknown') === source
      ).length;
    });
  });

  const series = statuses.map(status => {
    return {
      name: status,
      type: 'bar',
      stack: 'total',
      emphasis: {
        focus: 'series'
      },
      data: sources.map(source => dataMap[status][source] || 0)
    };
  });

  return {
    title: {
      text: 'Applications by Status and Source',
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
      data: statuses,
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
      data: sources,
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: 'Number of Applications'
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
  fetchAllApplications(); // For the chart data
};

const debouncedApplyFiltersAndSearch = debounce(applyFiltersAndSearch, 300); // Debounce by 300ms

const screenWithAI = () => {
  alert('Sàng lọc bằng AI functionality not yet implemented.');
};

const selectForInterview = () => {
  alert('Chọn phỏng vấn functionality not yet implemented.');
};

const sendRejectionEmail = () => {
  alert('Gửi email từ chối functionality not yet implemented.');
};

const formatDate = (dateString) => {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-CA'); // YYYY-MM-DD format
};

const getStatusBadgeClass = (status) => {
  switch (status) {
    case 'Fit':
      return 'status-badge status-fit';
    case 'Under Review':
      return 'status-badge status-review';
    case 'Unfit':
      return 'status-badge status-unfit';
    case 'New':
      return 'status-badge status-new';
    default:
      return 'status-badge';
  }
};

onMounted(() => {
  fetchJobOpenings();
  applyFiltersAndSearch();
});

watch(jobOpeningsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    jobOpenings.value = newData;
    if (!selectedJobOpening.value && newData.length > 0) {
      selectedJobOpening.value = newData[0].name; // Select the first job opening by default
    }
    applyFiltersAndSearch();
  }
});

watch(data, (newData) => {
  if (newData && Array.isArray(newData)) {
    applications.value = newData;
    console.log("Application List data updated:", applications.value);
  } else {
    applications.value = [];
    console.log("Application List data is null or not an array.");
  }
}, { immediate: true });

watch(error, (newError) => {
  if (newError) {
    console.error("Error fetching data in ApplicationListView:", newError);
  }
});

watch(allApplicationsData, (newData) => {
  if (newData && Array.isArray(newData)) {
    allApplications.value = newData;
    console.log("All Applications data updated for charts:", allApplications.value);
  } else {
    allApplications.value = [];
    console.log("All Applications data for charts is null or not an array.");
  }
}, { immediate: true });

watch(allApplicationsError, (newError) => {
  if (newError) {
    console.error("Error fetching all applications for charts:", newError);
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