<template>
  <div id="iozrm-3-3-2" class="gjs-grid-column left-column">
    <!-- History Logo Section -->
    <div id="iqd6k-3-3-2" class="gjs-grid-row">
      <div id="iiz7h-3-3-2" class="gjs-grid-column">
        <h1 id="i2cdk-5-2">AI Agent</h1>
      </div>
      <div id="iq22g-5-2" class="gjs-grid-column">
        <img id="i8yyw-5-2" src="../assets/menu_svgrepo_com__1_.svg"/> <!-- Updated path -->
      </div>
    </div>
    <!-- New Chat Button -->
    <button type="button" id="iqhnio" class="chat-history-button" @click="createNewChat">New Chat</button>
    <!-- History Toggle Button -->
    <button type="button" id="history-toggle-button" title="Collapse History" @click="toggleHistory" ref="historyToggleButtonRef">
      <i id="i32cl1p" class="fas fa-chevron-up" ref="toggleIconRef"></i> <!-- Start with 'up' icon -->
    </button>
    <!-- Chat History Scroll Area -->
    <div id="i3uvw-5-2" class="gjs-grid-column chat-history chat-history-scroll-area" ref="historyScrollAreaRef">
      <ul class="history-tabs">
        <button :class="{ 'tab-item': true, active: activeTab === 'conversations' }" @click="switchTab('conversations')">Conversations</button>
        <button :class="{ 'tab-item': true, active: activeTab === 'chains-of-action' }" @click="switchTab('chains-of-action')">Chains of Action</button>
      </ul>

      <div v-if="activeTab === 'conversations'" class="conversation-list">
        <div v-for="(conversationsInGroup, groupName) in groupedConversations" :key="groupName">
          <div class="history-group-title">{{ groupName }}</div>
          <div v-for="conversation in conversationsInGroup" :key="conversation.name" class="gjs-grid-row chat-history-item-row" @click="navigateToConversation(conversation.name)">
            <div class="gjs-grid-column chat-history-item-col-1">
              <div class="chat-history-item-title">{{ conversation.title || conversation.name }}</div>
            </div>
            <div class="gjs-grid-column chat-history-item-col-2">
              <img src="../assets/options_svgrepo_com.svg" class="chat-history-item-option"/>
            </div>
          </div>
        </div>
        <p v-if="safeConversations?.length === 0">No conversations yet.</p>
      </div>

      <div v-else-if="activeTab === 'chains-of-action'" class="chain-of-action-list">
        <div v-for="(chainsInGroup, groupName) in groupedChainsOfAction" :key="groupName">
          <div class="history-group-title">{{ groupName }}</div>
          <div v-for="chain in chainsInGroup" :key="chain.name" class="gjs-grid-row chat-history-item-row" @click="navigateToChainOfAction(chain.name)">
            <div class="gjs-grid-column chat-history-item-col-1">
              <div class="chat-history-item-title">{{ chain.name }}</div>
            </div>
            <div class="gjs-grid-column chat-history-item-col-2">
              <img src="../assets/options_svgrepo_com.svg" class="chat-history-item-option"/>
            </div>
          </div>
        </div>
        <p v-if="safeChainsOfAction?.length === 0">No chains of action yet.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue';
import { useFrappeFetch } from "frappe-ui";
import { useRouter } from 'vue-router';

// Refs for DOM elements
const historyToggleButtonRef = ref(null);
const historyScrollAreaRef = ref(null);
const toggleIconRef = ref(null);
const collapsedHistoryViewRef = ref(null); // Keep this ref for toggleHistory function, even if the element is removed
 
// Reactive state for conversations and chains of action
const conversations = ref([]);
const chainsOfAction = ref([]);
 
const safeConversations = computed(() => conversations.value || []);
const safeChainsOfAction = computed(() => chainsOfAction.value || []);
const activeTab = ref('conversations'); // 'conversations' or 'chains-of-action'
 
const router = useRouter();
 
// Helper function to get time ago string
const getTimeAgo = (dateString) => {
  const now = new Date();
  const date = new Date(dateString);
  const diffSeconds = Math.floor((now - date) / 1000);
  const diffMinutes = Math.floor(diffSeconds / 60);
  const diffHours = Math.floor(diffMinutes / 60);
  const diffDays = Math.floor(diffHours / 24);
  const diffWeeks = Math.floor(diffDays / 7);
  const diffMonths = Math.floor(diffDays / 30.44); // Average days in a month
  const diffYears = Math.floor(diffDays / 365.25); // Average days in a year
 
  if (diffDays === 0) {
    if (diffHours === 0) {
      if (diffMinutes === 0) {
        return 'Vừa xong';
      }
      return `${diffMinutes} phút trước`;
    }
    return 'Hôm nay';
  } else if (diffDays === 1) {
    return '1 ngày trước';
  } else if (diffDays < 7) {
    return `${diffDays} ngày trước`;
  } else if (diffWeeks === 1) {
    return '1 tuần trước';
  } else if (diffWeeks < 4) {
    return `${diffWeeks} tuần trước`;
  } else if (diffMonths === 1) {
    return '1 tháng trước';
  } else if (diffMonths < 12) {
    return `${diffMonths} tháng trước`;
  } else if (diffYears === 1) {
    return '1 năm trước';
  } else {
    return `${diffYears} năm trước`;
  }
};
 
// Computed property for grouped and sorted conversations
const groupedConversations = computed(() => {
  const groups = {};
  const sortedConversations = [...safeConversations.value].sort((a, b) => new Date(b.modified) - new Date(a.modified));
  sortedConversations.forEach(conv => {
    const timeAgo = getTimeAgo(conv.modified);
    if (!groups[timeAgo]) {
      groups[timeAgo] = [];
    }
    groups[timeAgo].push(conv);
  });
  return groups;
});
 
// Computed property for grouped and sorted chains of action
const groupedChainsOfAction = computed(() => {
  const groups = {};
  const sortedChains = [...safeChainsOfAction.value].sort((a, b) => new Date(b.modified) - new Date(a.modified));
  sortedChains.forEach(chain => {
    const timeAgo = getTimeAgo(chain.modified);
    if (!groups[timeAgo]) {
      groups[timeAgo] = [];
    }
    groups[timeAgo].push(chain);
  });
  return groups;
});
 
// --- History Toggle Logic ---
const toggleHistory = () => {
  const historyToggleButton = historyToggleButtonRef.value;
  const historyScrollArea = historyScrollAreaRef.value;
  const collapsedHistoryView = collapsedHistoryViewRef.value;
  const toggleIcon = toggleIconRef.value;
 
  if (historyToggleButton && historyScrollArea && collapsedHistoryView && toggleIcon) {
    const isCollapsed = historyScrollArea.classList.toggle('history-collapsed');
    collapsedHistoryView.classList.toggle('visible', isCollapsed);
 
    // Change icon and title based on collapsed state
    if (isCollapsed) {
      toggleIcon.classList.remove('fa-chevron-up');
      toggleIcon.classList.add('fa-chevron-down');
      historyToggleButton.title = "Expand History";
    } else {
      toggleIcon.classList.remove('fa-chevron-down');
      toggleIcon.classList.add('fa-chevron-up');
      historyToggleButton.title = "Collapse History";
    }
  } else {
    console.error("Could not find all required elements for history toggle:",
      { historyToggleButton, historyScrollArea, collapsedHistoryView, toggleIcon });
  }
};
 
// --- Tab Switching Logic ---
const fetchConversations = async () => {
  const { data, error, execute } = useFrappeFetch('/api/resource/Conversation?fields=["*"]&order_by=modified desc', {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
    immediate: false,
  });
  await execute();
  console.log("[DEBUG] fetchConversations - data:", data.value);
  console.log("[DEBUG] fetchConversations - error:", error.value);
  if (error.value) {
    console.error("Error fetching conversations:", error.value);
  } else if (data.value) {
    conversations.value = data.value;
  }
};
 
const fetchChainsOfAction = async () => {
  const { data, error, execute } = useFrappeFetch('/api/resource/Chain%20of%20Action?fields=["*"]&order_by=modified desc', {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
    immediate: false,
  });
  await execute();
  console.log("[DEBUG] fetchChainsOfAction - data:", data.value);
  console.log("[DEBUG] fetchChainsOfAction - error:", error.value);
  if (error.value) {
    console.error("Error fetching chains of action:", error.value);
  } else if (data.value) {
    chainsOfAction.value = data.value;
  }
};
 
const switchTab = (tabName) => {
  activeTab.value = tabName;
};
 
const navigateToConversation = (name) => {
  router.push({ name: 'conversation', params: { name } });
};
 
const navigateToChainOfAction = (name) => {
  router.push({ name: 'chain-of-action-view', params: { name } });
};
 
const createNewChat = async () => {
  // router.push({ name: 'conversation', params: { name: 'new' } });
 
  try {
    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };
 
    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }
 
    // Fetch the current logged-in user
    const userResponse = await fetch('/api/method/frappe.auth.get_logged_user', {
      method: 'GET',
      headers: headers,
    });
 
    if (!userResponse.ok) {
      throw new Error(`Failed to fetch logged-in user: ${userResponse.statusText}`);
    }
    const userData = await userResponse.json();
    const currentUser = userData.message; // Assuming the user ID is in data.message
 
    const response = await fetch('/api/resource/Conversation', {
      method: 'POST',
      headers: headers,
      body: JSON.stringify({
        title: 'New Chat', // You can set a default title or make it dynamic
        messages: [],
        user: currentUser // Add the current user
      }),
    });
 
    if (!response.ok) {
      let errorData = await response.json();
      throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
    }
 
    const data = await response.json();
    console.log("New conversation created:", data);
    
    // Navigate to the newly created conversation
    // navigateToConversation(data.data.name);
 
    router.push({ name: 'conversation', params: { name: data.data.name } });
 
 
  } catch (error) {
    console.error("Error creating new chat:", error);
    alert("Error creating new chat: " + error.message);
  }
};
 
onMounted(() => {
  // Always fetch the lists of conversations and chains of action
  fetchConversations();
  fetchChainsOfAction();
});
 
watch(activeTab, (newTab) => {
  if (newTab === 'conversations') {
    fetchConversations();
  } else if (newTab === 'chains-of-action') {
    fetchChainsOfAction();
  }
});
</script>

<style scoped>
.history-group-title {
  font-weight: bold;
  margin-top: 15px;
  margin-bottom: 5px;
  color: #ffffff; /* A distinct color for group titles */
  padding-left: 10px;
}
</style>
