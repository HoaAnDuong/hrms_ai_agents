<template>
  <div id="id4sxml-2-2-4" class="left-column gjs-grid-column resizable-x" ref="leftColumnRef">
    <div id="iqd6k-3-2-3-2-11-2-2-4" class="gjs-grid-row">
      <div id="iiz7h-3-2-3-2-11-2-2-4" class="gjs-grid-column">
        <h1 id="i2cdk-2-3-2-11-2-2-4">AI Agent</h1>
      </div>
      <div id="iq22g-2-3-2-11-2-2-4" class="gjs-grid-column">
        <img src="../assets/menu_svgrepo_com__1_.svg" id="i64tdrx"/> <!-- Updated path -->
      </div>
    </div>
    <button type="button" id="i6m5mt-2-3-2-11-2-2-4" class="chat-history-button" @click="createNewChat">New Chat</button>
    <!-- History Toggle Button -->
    <button type="button" id="history-toggle-button" title="Collapse History" @click="toggleHistory" ref="historyToggleButtonRef">
      <i id="i32cl1p" class="fas fa-chevron-up" ref="toggleIconRef"></i> <!-- Start with 'up' icon -->
    </button>
    <!-- Chat History Scroll Area -->
    <div id="i3uvw-3-2-2-6-2-2-4" class="gjs-grid-column chat-history-scroll-area" ref="historyScrollAreaRef">
      <ul class="history-tabs">
        <button :class="{ 'tab-item': true, active: activeTab === 'conversations' }" @click="switchTab('conversations')">Conversations</button>
        <button :class="{ 'tab-item': true, active: activeTab === 'chains-of-action' }" @click="switchTab('chains-of-action')">Chains of Action</button>
      </ul>

      <div v-if="activeTab === 'conversations'" class="conversation-list">
        <div v-for="(conversationsInGroup, groupName) in groupedConversations" :key="groupName">
          <div class="history-group-title">{{ groupName }}</div>
          <div v-for="conversation in conversationsInGroup" :key="conversation.name" class="gjs-grid-row chat-history-item-row">
            <div class="gjs-grid-column chat-history-item-col-1">
              <div class="chat-history-item-title" @click="navigateToConversation(conversation.name)">{{ conversation.title || conversation.name }}</div>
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
          <div v-for="chain in chainsInGroup" :key="chain.name" class="gjs-grid-row chat-history-item-row">
            <div class="gjs-grid-column chat-history-item-col-1">
              <div class="chat-history-item-title" @click="navigateToChainOfAction(chain.name)">{{ chain.name }}</div>
            </div>
            <div class="gjs-grid-column chat-history-item-col-2">
              <img src="../assets/options_svgrepo_com.svg" class="chat-history-item-option"/>
            </div>
          </div>
        </div>
        <p v-if="safeChainsOfAction?.length === 0">No chains of action yet.</p>
      </div>
    </div> <!-- End chat-history-scroll-area -->
    <!-- Collapsed History View (Tabs & Sample Convo) - KEPT AS IS -->
    <div id="isisdtf" class="collapsed-history-view" ref="collapsedHistoryViewRef" style="overflow-y: visible;">
      <!-- Display messages for the currently selected conversation or chain of action -->
      <button @click="backToList" class="back-to-list-button">Back to List</button>
      <div v-if="currentDocType === 'chains-of-action' && currentChainOfAction" class="gjs-grid-column">
        <h3>Chain of Action: {{ currentChainOfAction.name }}</h3>
        <p>{{ currentChainOfAction.description }}</p>
        <h4>Actions:</h4>
        <ul>
          <li v-for="action in currentChainOfAction?.actions" :key="action.name">
              Step {{ action.step_number }}: {{ action.action_type }} - {{ action.action_code }} (Status: {{ action.status }})
              <div v-if="action.execution_result">
                Execution Result: <pre>{{ action.execution_result }}</pre>
              </div>
              <div v-if="action.answer">
                Answer: <div v-html="renderMarkdown(action.answer)"></div>
              </div>
            </li>
          </ul>
 
          <!-- Display messages for Chain of Action -->
          <div v-if="messages && Array.isArray(messages) && messages.length > 0">
            <h4>Messages:</h4>
            <div v-for="(message, index) in (messages || [])" :key="message.name" :class="['gjs-grid-column', message.is_user ? 'message-item-column-reverse' : 'message-item-column']">
              <div id="i6hvpi" class="gjs-grid-row message-item-row">
                <div id="i18c24" class="gjs-grid-column message-item-inner-column">
                  <div id="i6v7e9" class="message-item-content">
                    <div class="message-sender">
                      {{ message.sender }}
                    </div>
                    <div v-html="renderMarkdown(message.message)"></div>
                  </div>
 
                  <div v-if="!message.is_user && message.result" class="chain-of-action">
                      <h3>Previous Context:</h3>
                      <div v-for="(toolData, toolIndex) in extractToolResult(message)" :key="toolIndex">
                        <h3>Tool: {{ toolData.toolName }}</h3>
                        <div v-if="toolData.toolResult?.length > 0">
                          <h4>Tool Result Table:</h4>
                          <table class="tool-result-table">
                            <thead>
                              <tr>
                                <th v-for="key in (toolData.toolResult?.[0] ? Object.keys(toolData.toolResult?.[0] || {}) : [])" :key="key">{{ key }}</th>
                              </tr>
                            </thead>
                            <tbody>
                              <tr v-for="(row, rowIndex) in (Array.isArray(toolData.toolResult) ? toolData.toolResult : [])" :key="rowIndex">
                                <td v-for="key in (toolData.toolResult?.[0] ? Object.keys(toolData.toolResult?.[0] || {}) : [])" :key="key">{{ row[key] }}</td>
                              </tr>
                            </tbody>
                          </table>
                        </div>
                        <div v-else-if="toolData.rawResult">
                          <h4>Tool Result:</h4>
                          <pre>{{ toolData.rawResult }}</pre>
                        </div>
                      </div>
                    </div>
 
                  <div v-if="!message.is_user && message.result" class="chain-of-action">
                      <h3>Chain of Action:</h3>
                      <pre v-if="message.result">{{ JSON.parse(message.result).chain_of_action }}</pre>
                    </div>
                    <!-- Move paused-input-area inside the v-for and display only for the last message -->
                    <div v-if="currentDocType === 'chains-of-action' && isPausedForConsideration && index === (messages?.length - 1)" class="paused-input-area">
                      <h4>User Input Required for Step {{ currentChainOfAction?.current_step }}:</h4>
                      <button @click="handlePausedStep('proceed')" class="btn-proceed">Process and Continue</button>
                      <button @click="handlePausedStep('reject')" class="btn-reject">Reject and Continue</button>
                      <button @click="handlePausedStep('end')" class="btn-end">End Step</button>
                      <button v-if="erpnextNavigationDetails" @click="triggerERPNextNavigation" class="btn-view-erpnext">View ERPNext Page</button>
                    </div>
                </div>
              </div>
            </div>
          </div>
      </div>
 
       <!-- Original message display for conversations -->
       <div v-else-if="currentDocType === 'conversations' && messages && messages.length > 0" v-for="message in messages" :key="message.name" :class="['gjs-grid-column', message.is_user ? 'message-item-column-reverse' : 'message-item-column']">
         
         <div id="i6hvpi" class="gjs-grid-row message-item-row">
           <div id="i18c24" class="gjs-grid-column message-item-inner-column">
             <div id="i6v7e9" class="message-item-content">
               <div class="message-sender">
                 {{ message.sender }}
               </div>
               <div v-html="renderMarkdown(message.message)"></div>
             </div>
               <!-- Display Chain of Action for AI messages -->
             <div v-if="!message.is_user && message.chainOfActionDetails" class="chain-of-action">
               <h3>Chain of Action:</h3>
               <a v-if="message.chainOfActionDetails?.url" :href="message.chainOfActionDetails.url" target="_blank">{{ message.chainOfActionDetails.url }}</a>
               <pre v-if="message.chainOfActionDetails?.description">{{ message.chainOfActionDetails.description }}</pre>
               <button class="light-button" @click="viewChainOfAction(message.chain_of_action)">View Chain of Action</button>
             </div>
           </div>
         </div>
       </div>
       <p v-else>Select a conversation or chain of action to view its history.</p>
     </div>
 
     <!-- START: Moved from ConversationView.vue - Message Section and Input Area -->
     <!-- The content of this section is now handled by the collapsed-history-view when history is collapsed -->
     <!-- The input area remains here -->
 
     <!-- Original Bottom Chat Input Area - MODIFIED TO USE CONVERSATIONVIEW'S INPUT LOGIC -->
     <div id="iinnvcj-2-2-4" class="chat-input-area gjs-grid-column">
       <div id="ish7dzb-2-2-4" class="gjs-grid-row">
         <!-- Buttons for paused chain of action -->
         <!-- <div v-if="currentDocType === 'chains-of-action' && isPausedForConsideration" class="paused-input-area">
           <h4>User Input Required for Step {{ currentChainOfAction?.current_step }}:</h4>
           <button @click="handlePausedStep('proceed')" class="btn-proceed">Process and Continue</button>
           <button @click="handlePausedStep('reject')" class="btn-reject">Reject and Continue</button>
           <button @click="handlePausedStep('end')" class="btn-end">End Step</button>
         </div> -->
         <!-- Text Area -->
         <textarea v-model="userInput" placeholder="Enter your message..." id="i7usdom-2-2-4"></textarea>
       </div>
       <div id="ixhi6h8-2-2-4" class="gjs-grid-row">
         <div id="iut30rf-2-2-4" class="input-buttons-left">
           <input type="file" ref="fileInput" style="display:none" @change="handleFileSelect" />
           <button type="button" title="Attach File" id="iu9t9qd-2-2-4" class="attach-button" @click="$refs.fileInput.click()">
             <i id="i5yawgf-2-2-4" class="fa-solid fa-paperclip"></i>
           </button>
           <div class="uploaded-file-info" v-if="uploadedFile">
             Uploaded File: <a :href="uploadedFile.file_url" target="_blank">{{ uploadedFile.file_url }}</a>
           </div>
         </div>
         <div id="ilpfgxk-2-2-4" class="input-buttons-right">
           <button type="button" title="Send Message" id="ivdjq7g-2-2-4" class="send-button" @click="currentDocType === 'chains-of-action' ? (isPausedForConsideration ? handlePausedStep('proceed') : executeChain()) : sendMessage()">
             <i id="ivyh3gh-2-2-4" class="fa-solid fa-paper-plane"></i>
           </button>
           <span v-if="isLoading" class="loading-indicator">Sending...</span>
         </div>
       </div>
     </div>
  <div class="resizer-handle" ref="resizerHandleRef"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted, computed } from 'vue';
import { useFrappeFetch } from "frappe-ui";
import { useRoute, useRouter } from 'vue-router';
import { marked } from 'marked';
import { FileUploadHandler } from 'frappe-ui';

// Props to receive the selected document name and type from parent
const props = defineProps({
  selectedDocName: {
    type: String,
    default: null
  },
  selectedDocType: {
    type: String,
    default: 'conversations' // 'conversations' or 'chains-of-action'
  }
});

const emit = defineEmits(['update:selectedDocName', 'update:selectedDocType']);

// Maps ERPNext DocType names to their corresponding Vue router routes for details, form, and list views.
// This map is used by the AI agents' tools to navigate to relevant ERPNext pages.
const doctypeRouteMap = {
  "Appointment Letter": { details: "appointment-letter-details", form: "appointment-letter-form", list: "appointment-letter-list" },
  "Appraisal": { details: "appraisal-details", form: "appraisal-form", list: "appraisal-list" },
  "Appraisal Cycle": { details: "appraisal-cycle-details", form: "appraisal-cycle-form", list: "appraisal-cycle-list" },
  "Appraisal Template": { details: "appraisal-template-details", form: "appraisal-template-form" },
  "Department": { details: "department-details", list: "department-list" },
  "Designation": { details: "designation-details", form: "designation-form", list: "designation-list" },
  "Employee": { details: "employee-profile", list: "employee-list" },
  "Employee Performance Feedback": { details: "employee-performance-feedback-details", form: "employee-performance-feedback-form", list: "employee-performance-feedback-list" },
  "Employee Referral": { details: "employee-referral-details", form: "employee-referral-form", list: "employee-referral-list" },
  "Goal": { details: "goal-details", form: "goal-form", list: "goal-list" },
  "Interview": { details: "interview-details", form: "interview-form", list: "interview-list" },
  "Interview Feedback": { details: "interview-feedback-details", form: "interview-feedback-form", list: "interview-feedback-list" },
  "Interview Round": { details: "interview-round-details", form: "interview-round-form", list: "interview-round-list" },
  "Interview Type": { details: "interview-type-details", form: "interview-type-form", list: "interview-type-list" },
  "Job Applicant": { details: "job-applicant-details", form: "job-applicant-form", list: "job-applicant-list" },
  "Job Offer": { details: "job-offer-details", form: "job-offer-form", list: "job-offer-list" },
  "Job Opening": { details: "job-opening-details", form: "job-opening-form", list: "job-opening-list" },
  "Job Requisition": { details: "job-requisition-details", form: "job-requisition-form", list: "job-requisition-list" },
  "KRA": { details: "kra-details", form: "kra-form", list: "kra-list" },
  "Performance": { details: "performance-details", form: "performance-form", list: "performance-list" },
  "Position": { details: "position-details", list: "position-list" },
  "Resignation": { details: "resignation-details", form: "resignation-form", list: "resignation-list" },
  "Staffing Plan": { details: "staffing-plan-details", form: "staffing-plan-form", list: "staffing-plan-list" },
};

// Handles navigation to ERPNext pages based on the tool name and its arguments.
// This function is designed to work with generic ERPNext document manipulation tools
// (create, update, get, list) which are often wrapped by more specific agentic tools.
const handleERPNextToolNavigation = (toolName, args, result) => {
  let doctypeName = args.doctype_name;
  let navigationData = args.data; // Default to args.data for erpnext_ tools

  // Attempt to extract doctype name and data from new tool name patterns if not provided in args
  if (!doctypeName) {
    if (toolName.startsWith("create_") && toolName.endsWith("_records")) {
      doctypeName = toolName.substring("create_".length, toolName.length - "_records".length).replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
      const dataKey = toolName.substring("create_".length, toolName.length - "_records".length) + "s_data";
      if (args[dataKey] && Array.isArray(args[dataKey]) && args[dataKey].length > 0) {
        navigationData = args[dataKey][0]; // Use the first item for navigation
      } else {
        console.warn(`No data found in args.${dataKey} for tool: ${toolName}`);
        navigationData = null; // No data to navigate with
      }
    } else if (toolName.startsWith("update_") && toolName.endsWith("_records")) {
      doctypeName = toolName.substring("update_".length, toolName.length - "_records".length).replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
      const dataKey = toolName.substring("update_".length, toolName.length - "_records".length) + "s_data";
       if (args[dataKey] && Array.isArray(args[dataKey]) && args[dataKey].length > 0) {
        navigationData = args[dataKey][0]; // Use the first item for navigation
      } else {
        console.warn(`No data found in args.${dataKey} for tool: ${toolName}`);
        navigationData = null; // No data to navigate with
      }
    } else if (toolName.startsWith("list_") && toolName.endsWith("s")) {
      doctypeName = toolName.substring("list_".length, toolName.length - 1).replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
      navigationData = null; // No specific data needed for list view
    }
  }

  if (!doctypeName || !doctypeRouteMap[doctypeName]) {
    console.warn(`No route mapping found for DocType: ${doctypeName} (derived from tool: ${toolName})`);
    return;
  }

  const routeInfo = doctypeRouteMap[doctypeName];

  if (toolName.startsWith("erpnext_create_document") || toolName.startsWith("create_")) {
    console.log(`Navigating to create new ${doctypeName} with data:`, navigationData);
    router.push({
      name: routeInfo.form || routeInfo.details,
      query: {
        initialData: navigationData ? JSON.stringify(navigationData) : undefined // Pass data if available
      }
    });
  } else if (toolName.startsWith("erpnext_update_document") || toolName.startsWith("erpnext_get_document") || toolName.startsWith("update_")) {
    const documentName = args.document_name || (result && result.name);
    if (documentName) {
      console.log(`Navigating to view/edit ${doctypeName} document: ${documentName}`);
      router.push({
        name: routeInfo.details,
        params: { name: documentName },
        query: {
          initialData: navigationData ? JSON.stringify(navigationData) : (result ? JSON.stringify(result) : undefined) // Pass data if available, fallback to result
        }
      });
    } else {
      console.warn(`Cannot navigate for ${toolName}: document_name not found in args or result.`);
    }
  } else if (toolName.startsWith("erpnext_list_documents") || toolName.startsWith("list_")) {
    console.log(`Navigating to list view for ${doctypeName}`);
    router.push({
      name: routeInfo.list
    });
  }
};

// Refs for DOM elements
const historyToggleButtonRef = ref(null);
const historyScrollAreaRef = ref(null);
const toggleIconRef = ref(null);
const collapsedHistoryViewRef = ref(null);
const leftColumnRef = ref(null); // Ref for the left-column div
const resizerHandleRef = ref(null); // Ref for the resizer handle

// Reactive state for conversations and chains of action
const conversations = ref([]);
const chainsOfAction = ref([]);

const safeConversations = computed(() => conversations.value || []);
const safeChainsOfAction = computed(() => chainsOfAction.value || []);
const activeTab = ref('conversations'); // 'conversations' or 'chains-of-action'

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

const route = useRoute();
const router = useRouter();

// docName and selectedDocType will now come from props, but we'll use internal refs for reactivity
const currentDocName = ref(props.selectedDocName);
const currentDocType = ref(props.selectedDocType);

// Fetch conversation data only if it's the conversation route
const { data: conversationData, error: conversationError, isFetching: isFetchingConversation, execute: fetchConversation } = useFrappeFetch(() => currentDocType.value === 'conversations' && currentDocName.value ? `/api/resource/Conversation/${currentDocName.value}` : null, {
  method: 'GET',
  headers: {
    'Accept': 'application/json',
  },
  immediate: false,
});

const conversationDetails = ref(null);
const messages = ref([]);
const uploadedFile = ref(null);
const userInput = ref('');
const isLoading = ref(false); // Loading state
const fetchInterval = ref(null); // For interval fetching
const executingChain = ref(false); // State to indicate if a chain is being executed
const currentChainOfAction = ref(null); // To store the current chain of action document
const isPausedForConsideration = ref(false); // State to indicate if the chain is paused for user input
const isLoaded = ref(false);
const erpnextNavigationDetails = ref(null);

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

const navigateToConversation = async (name) => {
  currentDocName.value = name;
  currentDocType.value = 'conversations';
  currentChainOfAction.value = null; // Clear chain of action data when switching to conversation
  emit('update:selectedDocName', name);
  emit('update:selectedDocType', 'conversations');
  localStorage.setItem('lastSelectedDoc', JSON.stringify({ name, type: 'conversations' })); // Save to localStorage
  await fetchData(); // Fetch data for the newly selected conversation
  // Ensure history is collapsed and collapsed view is visible
  if (historyScrollAreaRef.value && !historyScrollAreaRef.value.classList.contains('history-collapsed')) {
    toggleHistory();
  } else if (collapsedHistoryViewRef.value) {
    collapsedHistoryViewRef.value.classList.add('visible');
  }
};

const navigateToChainOfAction = async (name) => {
  currentDocName.value = name;
  currentDocType.value = 'chains-of-action';
  messages.value = []; // Clear conversation messages when switching to chain of action
  emit('update:selectedDocName', name);
  emit('update:selectedDocType', 'chains-of-action');
  localStorage.setItem('lastSelectedDoc', JSON.stringify({ name, type: 'chains-of-action' })); // Save to localStorage
  await fetchData(); // Fetch data for the newly selected chain of action
  if (currentDocType.value === 'chains-of-action' && !isPausedForConsideration.value && currentChainOfAction.value?.current_message) {
    executeChain();
  }
  // Ensure history is collapsed and collapsed view is visible
  if (historyScrollAreaRef.value && !historyScrollAreaRef.value.classList.contains('history-collapsed')) {
    toggleHistory();
  } else if (collapsedHistoryViewRef.value) {
    collapsedHistoryViewRef.value.classList.add('visible');
  }
};

const createNewChat = async () => {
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
    navigateToConversation(data.data.name);

    // Clear input area
    userInput.value = '';
    uploadedFile.value = null;

  } catch (error) {
    console.error("Error creating new chat:", error);
    alert("Error creating new chat: " + error.message);
  }
};

const fetchData = async () => {
  console.log("[DEBUG] fetchData called. currentDocType:", currentDocType.value, "currentDocName:", currentDocName.value);
  try {
    if (currentDocType.value === 'conversations' && currentDocName.value) {
      await fetchConversation();
      console.log("[DEBUG] Conversation Data fetched:", conversationData.value);
      console.log("[DEBUG] Messages after fetchConversation:", messages.value);
    } else if (currentDocType.value === 'chains-of-action' && currentDocName.value) {
       const chainDetails = await fetchChainOfActionDetails(currentDocName.value);
       if (chainDetails) {
         currentChainOfAction.value = chainDetails;
         messages.value = chainDetails.messages || []; // Assign chain of action messages to messages.value
         console.log("[DEBUG] Messages after assigning from chainDetails:", messages.value); // Add this line
         executingChain.value = true;
         console.log("[DEBUG] currentChainOfAction updated:", currentChainOfAction.value);
         console.log("[DEBUG] Chain of Action Messages:", currentChainOfAction.value?.messages);
 
         // Check if the fetched chain is paused for user consideration
         const currentAction = chainDetails.actions?.[chainDetails.current_step - 1];
         if (currentAction && currentAction.pause_for_user_consideration && currentAction.status === "Executing") {
           isPausedForConsideration.value = true;
         } else {
           isPausedForConsideration.value = false; // Ensure it's false if not paused
         }
 
         if (!isLoaded.value) {
           if(chainDetails.current_message) userInput.value = chainDetails.current_message;
           if(chainDetails.current_file_relative_url) uploadedFile.value = { file_url: chainDetails.current_file_relative_url };
           isLoaded.value = true;
         }
       } else {
         console.error(`Failed to fetch Chain of Action: ${currentDocName.value}`);
       }
     } else {
       console.log("[DEBUG] No docName or docType, skipping data fetch.");
     }
   } catch (error) {
     console.error("Error fetching data in ChatHistorySection:", error);
   }
 };

const renderMarkdown = (text) => {
 return marked(text);
};

const extractToolResult = (message) => {
  if (message && message.result) {
    try {
      const parsedMessageResult = JSON.parse(message.result);
      if (parsedMessageResult.previous_execution_context_summary) {
        const summary = parsedMessageResult.previous_execution_context_summary;
        const regex = /\[\s*\{"step":\s*\d+,\s*"type":\s*"tool",\s*"name":\s*".*?",\s*"args":\s*\{.*?\},(?:\s*"result":\s*\[.*?\])?\}\s*(?:,\s*\{"step":\s*\d+,\s*"type":\s*"tool",\s*"name":\s*".*?",\s*"args":\s*\{.*?\},(?:\s*"result":\s*\[.*?\])?\}\s*)*\]/s;
        const match = summary.match(regex);

        if (match && match[0]) {
          const extractedJsonString = match[0];
          const parsedSummary = JSON.parse(extractedJsonString);
          const extractedData = [];

          if (Array.isArray(parsedSummary)) {
            for (const toolExecution of parsedSummary) {
              if (toolExecution && toolExecution.name) {
                if (toolExecution.result && Array.isArray(toolExecution.result)) {
                  extractedData.push({
                    toolName: toolExecution.name,
                    toolResult: toolExecution.result
                  });
                } else if (toolExecution.result !== undefined) {
                  extractedData.push({
                    toolName: toolExecution.name,
                    rawResult: JSON.stringify(toolExecution.result, null, 2)
                  });
                }
              }
            }
          }
          return extractedData;
        }
      }
    } catch (e) {
      console.error("Error parsing message result or summary for table:", e);
      return []; // Return an empty array instead of null to prevent .length errors
    }
  }
  return []; // Return an empty array instead of null to prevent .length errors
};

const handleFileUploadSuccess = (uploadedFiles) => {
 console.log("Files uploaded successfully:", uploadedFiles);
};

const handleFileUploadError = (error) => {
 console.error("Error uploading files:", error);
};

const handleFileSelect = async (event) => {
  const file = event.target.files[0];
  if (file) {
    const fileUploadHandler = new FileUploadHandler();
    fileUploadHandler.on('finish', handleFileUploadSuccess);
    fileUploadHandler.on('error', handleFileUploadError);
    try {
      const result = await fileUploadHandler.upload(file, {
        private:true
      });
      console.log("Upload result:", result);
      uploadedFile.value = result;
    } catch (error) {
      console.error("Upload failed:", error);
    }
  }
};

const sendMessage = async () => {
  if (isLoading.value || (!userInput.value && !uploadedFile.value)) {
    return;
  }
 
   isLoading.value = true;
   const payload = {
     user_input: userInput.value,
     doc_name: currentDocName.value,
     file_relative_url: uploadedFile.value ? uploadedFile.value.file_url : null,
   };
 
   messages.value.push({
     sender: 'You',
     message: userInput.value,
     timestamp: new Date().toISOString(),
     is_user: true,
   });
 
   userInput.value = '';
   uploadedFile.value = null;
 
   try {
     const formData = new FormData();
     for (const key in payload) {
       if (payload[key] !== null && payload[key] !== undefined) {
         formData.append(key, payload[key]);
       }
     }
 
     const params = new URLSearchParams();
     for (const key in payload) {
       if (payload[key] !== null && payload[key] !== undefined) {
         params.append(key, payload[key]);
       }
     }
     const url = `/api/method/hrms_ai_agents.hr_ai_agents.doctype.conversation.conversation.send_routing_message_endpoint?${params.toString()}`;
 
     const { data, error, execute } = useFrappeFetch(url, {
       method: 'POST',
       immediate: false,
     });
     
     try {
       await execute();

       fetchData();
 
       if (error.value) {
         console.error("Error invoking endpoint:", error.value);
       } else if (data.value) {
         console.log("Endpoint response:", data.value);
         
       }
     } catch (unexpectedError) {
       console.error("Unexpected error during endpoint invocation:", unexpectedError);
     } finally {
       isLoading.value = false;
     }
   } catch (outerError) {
     console.error("Error in sendMessage function:", outerError);
     isLoading.value = false;
   }
 };
 
 const toSnakeCase = (str) => {
  return str.replace(/\s+/g, '_').toLowerCase();
};

const fetchChainOfActionDetails = async (name) => {
  const { data, error, execute } = useFrappeFetch(() => `/api/resource/Chain%20of%20Action/${name}`, {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
    immediate: false,
  });
  await execute();
  if (error.value) {
    console.error(`Error fetching Chain of Action ${name}:`, error.value);
    return null;
  }
  return data.value;
};

const viewChainOfAction = (chainName) => {
  navigateToChainOfAction(chainName);
};

const executeChain = async () => {
  console.log(currentChainOfAction.value);
  if (!currentChainOfAction.value) {
    console.error("No Chain of Action selected for execution.");
    return;
  }

  isLoading.value = true;
  isPausedForConsideration.value = false;
  let currentStep = currentChainOfAction.value?.current_step;
  const totalSteps = currentChainOfAction.value?.actions?.length || 0;

  while (currentStep && currentStep <= totalSteps) {
    const currentAction = currentChainOfAction.value?.actions?.[currentStep - 1];

    if (currentAction && currentAction.pause_for_user_consideration && currentAction.status === "Executing") {
      isPausedForConsideration.value = true;
      isLoading.value = false;
      console.log("Paused for user consideration at step:", currentStep);

      // Check the actions in currentChainOfAction for tool invocations and trigger navigation
      return;
    }

    try {
      console.log(`Executing step ${currentStep}...`);
      const params = new URLSearchParams();
      if (currentChainOfAction.value?.name) {
        params.append('doc_name', currentChainOfAction.value.name);
      }
      if (userInput.value !== null && userInput.value !== undefined) {
        params.append('user_message', userInput.value);
      } else if (currentChainOfAction.value?.current_message !== null && currentChainOfAction.value?.current_message !== undefined) {
         params.append('user_message', currentChainOfAction.value.current_message);
      }

      if (uploadedFile.value !== null && uploadedFile.value !== undefined) {
        params.append('file_relative_url', uploadedFile.value.file_url);
      } else if (currentChainOfAction.value?.current_file_relative_url !== null && currentChainOfAction.value?.current_file_relative_url !== undefined) {
        params.append('file_relative_url', currentChainOfAction.value.current_file_relative_url);
      }

      const url = `/api/method/hrms_ai_agents.hr_ai_agents.doctype.chain_of_action.chain_of_action.execute_step?${params.toString()}`;

      const response = await useFrappeFetch(url, {
        method: 'GET',
        immediate: false,
      }).execute();
      const updatedChainDetails = await fetchChainOfActionDetails(currentChainOfAction.value?.name);
      console.log("[DEBUG] updatedChainDetails after fetch:", updatedChainDetails);
      if (updatedChainDetails) {
        currentChainOfAction.value = updatedChainDetails;
        console.log("[DEBUG] Before updating messages in executeChain. updatedChainDetails.messages:", updatedChainDetails.messages);
        messages.value = updatedChainDetails.messages || []; // Update messages after each step
        console.log("[DEBUG] After updating messages in executeChain. messages.value:", messages.value);
        currentStep = updatedChainDetails?.current_step;
        console.log("[DEBUG] currentStep:", currentStep); // Added debug log

      } else {
         console.error("Failed to refetch chain details after step execution.");
         executingChain.value = false;
         isLoading.value = false;
         break;
       }

       const updatedCurrentAction = updatedChainDetails?.actions?.[currentStep - 1];
       if (updatedCurrentAction && updatedCurrentAction.pause_for_user_consideration && updatedCurrentAction.status === "Executing") {
         isPausedForConsideration.value = true;
         isLoading.value = false;
         console.log("Paused for user consideration at step:", currentStep);
         break;
       }

       } catch (error) {
         console.error("Error executing step:", error);
         executingChain.value = false;
         isLoading.value = false;
         break;
       }
     }

     if (!isPausedForConsideration.value) {
         isLoading.value = false;
     }
   };

const triggerERPNextNavigation = () => {
  if (erpnextNavigationDetails.value) {
    handleERPNextToolNavigation(
      erpnextNavigationDetails.value.toolName,
      erpnextNavigationDetails.value.toolArgs,
      erpnextNavigationDetails.value.toolResult
    );
    erpnextNavigationDetails.value = null; // Clear after navigation
  }
};

const handlePausedStep = async (action) => {

  if (!currentChainOfAction.value) {
    console.error("No Chain of Action selected for handling paused step.");
    return;
  }

  if (action === 'proceed' && !userInput.value) {
    alert("User input is required to proceed with this step.");
    isPausedForConsideration.value = true;
    isLoading.value = false;
    return;
  }

  isLoading.value = true;
  isPausedForConsideration.value = false;

  let allow_execute = null;
  let rollback = null;

  if (action === 'proceed') {
    allow_execute = true;
    rollback = true;
  } else if (action === 'reject') {
    allow_execute = false;
    rollback = true;
    erpnextNavigationDetails.value = null; // Clear if rejecting
  } else if (action === 'end') {
    allow_execute = false;
    rollback = false;
    executingChain.value = false;
    isLoading.value = false;
    erpnextNavigationDetails.value = null; // Clear if ending
  }

  try {
    console.log(`Handling paused step ${currentChainOfAction.value?.current_step} with action: ${action}`);
    
    const params = new URLSearchParams();
    if (currentChainOfAction.value?.name) {
      params.append('doc_name', currentChainOfAction.value.name);
    }
    if (userInput.value !== null && userInput.value !== undefined) {
      params.append('user_message', userInput.value);
    }
    if (uploadedFile.value !== null && uploadedFile.value !== undefined) {
      params.append('file_relative_url', uploadedFile.value.file_url);
    }
    if (allow_execute !== null && allow_execute !== undefined) {
      params.append('allow_execute', allow_execute);
    }
    if (rollback !== null && rollback !== undefined) {
      params.append('rollback', rollback);
    }

    const url = `/api/method/hrms_ai_agents.hr_ai_agents.doctype.chain_of_action.chain_of_action.execute_step?${params.toString()}`;

    const response = await useFrappeFetch(url, {
      method: 'POST',
      immediate: false,
    }).execute();

    const updatedChainDetails = await fetchChainOfActionDetails(currentChainOfAction.value.name);
    if (updatedChainDetails) {
      currentChainOfAction.value = updatedChainDetails;
      console.log("[DEBUG] Before updating messages in handlePausedStep. updatedChainDetails.messages:", updatedChainDetails.messages);
      messages.value = updatedChainDetails.messages || []; // Update messages after handling paused step
      console.log("[DEBUG] After updating messages in handlePausedStep. messages.value:", messages.value);
    }

    // Only execute chain if action is not 'end'
    if (action !== 'end') {
      executeChain();
    }

  } catch (error) {
    console.error("Error handling paused step:", error);
    executingChain.value = false;
  } finally {
    isLoading.value = false;
    userInput.value = '';
    uploadedFile.value = null;
  }
};

const stopChainExecution = () => {
  const conversationId = currentChainOfAction.value?.conversation;
  executingChain.value = false;
  currentChainOfAction.value = null;
  isPausedForConsideration.value = false;
  isLoading.value = false;
  userInput.value = '';
  uploadedFile.value = null;

  if (conversationId) {
    router.push({ name: 'conversation', params: { name: conversationId } });
    currentDocName.value = conversationId;
    currentDocType.value = 'conversations';
    emit('update:selectedDocName', conversationId);
    emit('update:selectedDocType', 'conversations');
  } else {
    console.warn("No conversation ID found for the current chain of action. Navigating to default.");
    fetchData();
  }
};

const startFetchingInterval = () => {
  if (fetchInterval.value) {
    clearInterval(fetchInterval.value);
  }
  fetchInterval.value = setInterval(() => {
    console.log("Fetching data via interval...");
    fetchData();
  }, 5000);
};

onMounted(async () => {
  // Always fetch the lists of conversations and chains of action
  fetchConversations();
  fetchChainsOfAction();

  // Try to load from localStorage first
  const lastSelectedDoc = localStorage.getItem('lastSelectedDoc');
  if (lastSelectedDoc) {
    try {
      const { name, type } = JSON.parse(lastSelectedDoc);
      if (name && type) {
        currentDocName.value = name;
        currentDocType.value = type;
        await fetchData();
        if (currentDocName.value) {
          if (historyScrollAreaRef.value && !historyScrollAreaRef.value.classList.contains('history-collapsed')) {
            toggleHistory();
          } else if (collapsedHistoryViewRef.value) {
            collapsedHistoryViewRef.value.classList.add('visible');
          }
        }
      }
    } catch (e) {
      console.error("Error parsing lastSelectedDoc from localStorage:", e);
      localStorage.removeItem('lastSelectedDoc'); // Clear invalid entry
    }
  } else if (props.selectedDocName && props.selectedDocType) { // Fallback to props
    currentDocName.value = props.selectedDocName;
    currentDocType.value = props.selectedDocType;
    await fetchData(); // Fetch details for the selected doc
    if (currentDocName.value) { // If a document is selected, collapse history
      if (historyScrollAreaRef.value && !historyScrollAreaRef.value.classList.contains('history-collapsed')) {
        toggleHistory();
      } else if (collapsedHistoryViewRef.value) {
        collapsedHistoryViewRef.value.classList.add('visible');
      }
    }
  } else if (route.params.name) { // Fallback to route params if no props are provided (e.g., direct navigation)
    currentDocName.value = route.params.name;
    currentDocType.value = route.name === 'conversation' ? 'conversations' : (route.name === 'chain-of-action-view' ? 'chains-of-action' : null);
    if (currentDocType.value) { // Only fetch if a valid type is determined from route
      await fetchData();
      if (currentDocName.value) { // If a document is selected, collapse history
        if (historyScrollAreaRef.value && !historyScrollAreaRef.value.classList.contains('history-collapsed')) {
          toggleHistory();
        } else if (collapsedHistoryViewRef.value) {
          collapsedHistoryViewRef.value.classList.add('visible');
        }
      }
    } else {
      // If route param exists but type is unknown, ensure currentDocName is null to prevent fetching
      currentDocName.value = null;
    }
  } else {
    // If no props or route params, ensure no document is selected by default
    currentDocName.value = null;
    currentDocType.value = null;
  }

  // Start fetching interval only if a conversation is selected initially
  if (currentDocType.value === 'conversations' && currentDocName.value) {
    startFetchingInterval();
  } else {
    clearInterval(fetchInterval.value); // Ensure no interval is running if no conversation is selected
  }
  
  if (currentDocType.value === 'chains-of-action' && currentDocName.value && currentChainOfAction.value?.current_message) {
    // Execute chain only if not paused, as fetchData will set isPausedForConsideration
    // executeChain() itself handles the pause logic.
    executeChain();
  }
});
 
 onUnmounted(() => {
   if (fetchInterval.value) {
     clearInterval(fetchInterval.value);
   }
   // Clean up event listeners when component is unmounted
   if (resizerHandleRef.value) {
     resizerHandleRef.value.removeEventListener('mousedown', startResize);
   }
   window.removeEventListener('mousemove', resize);
   window.removeEventListener('mouseup', stopResize);
 });
 
 // Resizer Logic
 let isResizing = false;
 let startX = 0;
 let startWidth = 0;
 
 const startResize = (e) => {
   isResizing = true;
   startX = e.clientX;
   startWidth = leftColumnRef.value.offsetWidth;
   console.log('startResize: isResizing=', isResizing, 'startX=', startX, 'startWidth=', startWidth);
   console.log('leftColumnRef',leftColumnRef.value);
   window.addEventListener('mousemove', resize);
   window.addEventListener('mouseup', stopResize);
 };
 
 const resize = (e) => {
   if (!isResizing) return;
   const newWidth = startWidth + (e.clientX - startX);
   leftColumnRef.value.style.maxWidth = `${newWidth}px`;
   console.log('resize: newWidth=', newWidth, 'currentWidth=', leftColumnRef.value.style.maxWidth);
   console.log('leftColumnRef',leftColumnRef.value);
 };
 
 const stopResize = () => {
   isResizing = false;
   console.log('stopResize: isResizing=', isResizing);
   window.removeEventListener('mousemove', resize);
   window.removeEventListener('mouseup', stopResize);
 };
 
 onMounted(() => {
   // ... existing onMounted logic ...
   if (resizerHandleRef.value) {
     resizerHandleRef.value.addEventListener('mousedown', startResize);
   }
 });
 
 // Watch for changes in props
watch(() => props.selectedDocName, (newName) => {
  console.log("[DEBUG] props.selectedDocName changed:", newName);
  currentDocName.value = newName;
  if (currentDocType.value === 'conversations') {
    currentChainOfAction.value = null; // Clear chain of action data
  } else if (currentDocType.value === 'chains-of-action') {
    messages.value = []; // Clear conversation messages
  }
  fetchData();
  if (currentDocType.value === 'conversations') {
    startFetchingInterval();
  } else if (currentDocType.value === 'chains-of-action' && !isPausedForConsideration.value && currentChainOfAction.value?.current_message) {
    executeChain();
  } else {
    clearInterval(fetchInterval.value);
  }
  if (newName) { // If a document is selected, collapse history
    if (historyScrollAreaRef.value && !historyScrollAreaRef.value.classList.contains('history-collapsed')) {
      toggleHistory();
    } else if (collapsedHistoryViewRef.value) {
      collapsedHistoryViewRef.value.classList.add('visible');
    }
  }
});
 
watch(() => props.selectedDocType, (newType) => {
  console.log("[DEBUG] props.selectedDocType changed:", newType);
  currentDocType.value = newType;
  if (newType === 'conversations') {
    currentChainOfAction.value = null; // Clear chain of action data
  } else if (newType === 'chains-of-action') {
    messages.value = []; // Clear conversation messages
  }
  fetchData();
  if (newType === 'conversations') {
    startFetchingInterval();
  } else if (newType === 'chains-of-action' && !isPausedForConsideration.value && currentChainOfAction.value?.current_message) {
    executeChain();
  } else {
    clearInterval(fetchInterval.value);
  }
  if (props.selectedDocName) { // If a document is selected, collapse history
    if (historyScrollAreaRef.value && !historyScrollAreaRef.value.classList.contains('history-collapsed')) {
      toggleHistory();
    } else if (collapsedHistoryViewRef.value) {
      collapsedHistoryViewRef.value.classList.add('visible');
    }
  }
});

watch(activeTab, (newTab) => {
  if (newTab === 'conversations') {
    fetchConversations();
  } else if (newTab === 'chains-of-action') {
    fetchChainsOfAction();
  }
});

watch(conversationData, async (newData) => {
  console.log("[DEBUG] conversationData changed:", newData);
  if (newData) {
    conversationDetails.value = newData;
    if (newData.messages && Array.isArray(newData.messages)) {
      const fetchedMessages = [];
      for (const message of newData.messages) {
        if (!message.is_user && message.chain_of_action) {
          const chainOfActionDetails = await fetchChainOfActionDetails(message.chain_of_action);
          fetchedMessages.push({
            ...message,
            chainOfActionDetails: chainOfActionDetails ? {
              url: `http://172.28.15.17:8000/app/chain-of-action/${message.chain_of_action}`,
              description: chainOfActionDetails.description
            } : null
          });
        } else {
          fetchedMessages.push(message);
        }
      }
      messages.value = fetchedMessages;
      console.log("[DEBUG] messages updated:", messages.value);
    } else {
      messages.value = [];
      console.log("[DEBUG] messages set to empty array.");
    }
  } else {
    conversationDetails.value = null;
    messages.value = [];
    console.log("[DEBUG] conversationData is null, messages set to empty array.");
  }
}, { immediate: true });

watch(conversationError, (newError) => {
  if (newError) {
    console.error("Error fetching conversation details:", newError);
  }
});

// Watch for changes in currentChainOfAction to debug its messages
watch(currentChainOfAction, (newChain) => {
  console.log("[DEBUG] currentChainOfAction changed:", newChain);
  if (newChain && newChain.messages) {
    console.log("[DEBUG] currentChainOfAction messages:", newChain.messages);
  } else {
    console.log("[DEBUG] currentChainOfAction messages are empty or null.");
  }
}, { immediate: true });

// Watch for isPausedForConsideration to trigger ERPNext navigation
watch([isPausedForConsideration, currentChainOfAction], ([newIsPaused, newChain]) => {
  console.log("[newIsPaused, newChain]",[newIsPaused, newChain]);
  if (newIsPaused && newChain && newChain.actions) {
    const lastExecutedAction = newChain.actions.find(
      action => action.step_number === (newChain.current_step)
    );

    console.log("lastExecutedAction",lastExecutedAction);

    if (lastExecutedAction) { // Only for the first step
      let parsedExecutionResult = null;
      try {
        parsedExecutionResult = JSON.parse(lastExecutedAction.execution_result).chain_of_action;
      } catch (e) {
        console.warn("Could not parse tool execution result:", e);
      }

      console.log("parsedExecutionResult",parsedExecutionResult)

      if (parsedExecutionResult && Array.isArray(parsedExecutionResult) && parsedExecutionResult.length > 0) {
        const firstToolExecution = parsedExecutionResult[0];
        const toolName = firstToolExecution.name;
        const toolArgs = firstToolExecution.args;
        const toolResultForNavigation = firstToolExecution.result; // This is the actual result of the tool

        // Check if the tool name matches any of the navigation patterns
        // Handles erpnext_ tools, create/update _records tools, and list_ plural_object tools
        const navigationPatterns = /^(erpnext_|create_.*_records|update_.*_records|list_[a-zA-Z]+s)$/;
        if (toolName.match(navigationPatterns) && toolName !== "erpnext_delete_document") {
          erpnextNavigationDetails.value = {
            toolName: toolName,
            toolArgs: toolArgs,
            toolResult: toolResultForNavigation
          };
        } else {
          erpnextNavigationDetails.value = null;
        }
      } else {
        erpnextNavigationDetails.value = null;
      }
    } else {
      erpnextNavigationDetails.value = null; // Clear if not the first step
    }
  } else {
    erpnextNavigationDetails.value = null; // Clear if not paused or chain is not available
  }
  console.log("erpnextNavigationDetails.value",erpnextNavigationDetails.value);
}, { immediate: true });

const backToList = () => {
  currentDocName.value = null;
  currentDocType.value = null;
  messages.value = [];
  currentChainOfAction.value = null;
  isPausedForConsideration.value = false;
  isLoading.value = false;
  userInput.value = '';
  uploadedFile.value = null;
  localStorage.removeItem('lastSelectedDoc'); // Clear localStorage
  
  // Ensure history is expanded and collapsed view is hidden
  if (historyScrollAreaRef.value && historyScrollAreaRef.value.classList.contains('history-collapsed')) {
    toggleHistory();
  } else if (collapsedHistoryViewRef.value) {
    collapsedHistoryViewRef.value.classList.remove('visible');
  }
  
  // Optionally navigate to a default route if needed, or just stay on the current route
  // router.push({ name: 'home' }); // Example: if you have a home route
};
</script>

<style scoped>
.back-to-list-button {
  background-color: #61afef; /* Blue color */
  color: white;
  padding: 8px 12px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-bottom: 15px;
  font-size: 14px;
}

.back-to-list-button:hover {
  background-color: #529cd0; /* Darker blue on hover */
}

.history-group-title {
  font-weight: bold;
  margin-top: 15px;
  margin-bottom: 5px;
  color: #ffffff; /* A distinct color for group titles */
  padding-left: 10px;
}

.resizable-x {
  overflow: auto;
  min-width: 200px; /* Adjust as needed */
  max-width: 30vw; /* Adjust as needed */
  position: relative; /* Needed for resizer-handle positioning */
}

.resizer-handle {
  width: 10px; /* Width of the handle */
  cursor: ew-resize; /* East-west resize cursor */
  position: absolute; /* Position absolutely within the parent */
  right: 0; /* Align to the right edge of the parent */
  top: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.1); /* Semi-transparent background for visibility */
  z-index: 10; /* Ensure it's above other content */
}

/* Add styles for the message sender */
.message-sender {
  font-weight: bold;
  margin-bottom: 4px;
  color: #abb2bf; /* Changed to light text color */
}
 
.chain-of-action {
  margin: 10px;
  padding: 12px;
  background-color: #282c34; /* Dark background */
  border-radius: 8px;
}
 
.chain-of-action h3 {
  margin-top: 0;
  margin-bottom: 8px;
  color: #e06c75; /* Accent color for headings */
}
 
.chain-of-action pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: monospace;
  background-color: #21252b; /* Even darker background for code blocks */
  color: #abb2bf; /* Light text color */
}
 
/* Add styles for the attach file icon */
.attach-icon {
  font-size: 24px;
  cursor: pointer;
  margin-left: 8px;
  vertical-align: middle;
  filter: invert(80%); /* Adjust icon color for dark theme */
}
 
/* Style for the loading indicator */
.loading-indicator {
  margin-left: 10px;
  font-style: italic;
  color: #abb2bf; /* Light text color */
}
 
/* Style for the loading indicator */
 
.uploaded-file-info {
  margin: 5px;
  color: #abb2bf; /* Light text color */
}
 
.paused-input-area {
  border: 1px solid #3e4451; /* Darker border */
  padding: 15px;
  margin: 10px;
  border-radius: 8px;
  background-color: #282c34; /* Dark background */
}
 
.paused-input-area h4 {
  margin-top: 0;
  margin-bottom: 10px;
  color: #e06c75; /* Accent color */
}
 
.paused-input-area textarea {
  width: 100%;
  min-height: 80px;
  padding: 10px;
  border: 1px solid #3e4451; /* Darker border */
  border-radius: 4px;
  margin-bottom: 10px;
  background-color: #21252b; /* Dark background for textarea */
  color: #abb2bf; /* Light text color */
}
 
.paused-input-area button {
  margin-right: 10px;
  padding: 8px 15px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  color: white; /* Ensure button text is white */
}
 
.paused-input-area .btn-proceed {
  background-color: #98c379; /* Green for proceed */
}
 
.paused-input-area .btn-proceed:hover {
  background-color: #82b366;
}
 
.paused-input-area .btn-reject {
  background-color: #e06c75; /* Red for reject */
}
 
.paused-input-area .btn-reject:hover {
  background-color: #be5046;
}
 
.paused-input-area .btn-end {
  background-color: #6c757d; /* Gray for end */
}
 
.paused-input-area .btn-end:hover {
  background-color: #5a6268;
}
 
.paused-input-area .btn-view-erpnext {
  background-color: #61afef; /* Blue for view ERPNext */
}
 
.paused-input-area .btn-view-erpnext:hover {
  background-color: #529cd0;
}
 
/* Styles for the tool result table */
.tool-result-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 10px;
  overflow-x: auto;
  display: block;
  background-color: #21252b; /* Darker background for table */
  color: #abb2bf; /* Light text color */
}
 
.tool-result-table th,
.tool-result-table td {
  border: 1px solid #3e4451; /* Darker border */
  padding: 8px;
  text-align: left;
}
 
.tool-result-table th {
  background-color: #3e4451; /* Darker background for table headers */
  font-weight: bold;
  color: #61afef; /* Blue accent for table headers */
}
 
.tool-result-table tr:nth-child(even) {
  background-color: #282c34; /* Slightly lighter dark for even rows */
}
</style>
