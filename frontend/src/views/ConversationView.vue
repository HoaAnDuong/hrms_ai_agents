<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History Alt) -->
    <ChatHistorySectionAlt />

    <!-- Middle Column (Chat Section) -->
    
    <div id="ieme5-2-2" class="gjs-grid-column">
      <!-- Mobile Logo Section -->
      <MobileHeader />
      <!-- Header Buttons Section -->
      <div id="ido8e1-2-2-2" class="gjs-grid-row">
        <div id="imwyil-2-2-2" class="gjs-grid-column">
          <button type="button" id="i6y6kk-2-2-2">Action 1</button>
        </div>
        <div id="inqlb5-2-2-2" class="gjs-grid-column">
          <button type="button" id="iupih2-2-2-2">Action 1</button>
        </div>
      </div>
      <!-- Message Section -->
      <div id="i2amk8-2" class="gjs-grid-row">
        <!-- Conditional rendering for Chain of Action view -->
        <div v-if="isChainOfActionRoute && executingChain && currentChainOfAction" class="gjs-grid-column">
          <h3>Chain of Action: {{ currentChainOfAction.name }}</h3>
          <p>{{ currentChainOfAction.description }}</p>
          <h4>Actions:</h4>
          <ul>
            <li v-for="action in currentChainOfAction.actions" :key="action.name">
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
           <div v-if="currentChainOfAction.messages && currentChainOfAction.messages.length > 0">
             <h4>Messages:</h4>
             <div v-for="(message, index) in currentChainOfAction.messages" :key="message.name" :class="['gjs-grid-column', message.is_user ? 'message-item-column-reverse' : 'message-item-column']">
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
                      
                      <!-- <pre v-if="message.result">{{ (JSON.parse(message.result).previous_execution_context_summary) }}</pre> -->

                      <!-- New section for displaying extracted array as a table -->
                      <div v-for="(toolData, toolIndex) in extractToolResult(message)" :key="toolIndex">
                        <h3>Tool: {{ toolData.toolName }}</h3>
                        <div v-if="toolData.toolResult && toolData.toolResult.length > 0">
                          <h4>Tool Result Table:</h4>
                          <table class="tool-result-table">
                            <thead>
                              <tr>
                                <th v-for="key in Object.keys(toolData.toolResult[0])" :key="key">{{ key }}</th>
                              </tr>
                            </thead>
                            <tbody>
                              <tr v-for="(row, rowIndex) in toolData.toolResult" :key="rowIndex">
                                <td v-for="key in Object.keys(toolData.toolResult[0])" :key="key">{{ row[key] }}</td>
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
                    <div v-if="isChainOfActionRoute && isPausedForConsideration && index === currentChainOfAction.messages.length - 1" class="paused-input-area">
                      <h4>User Input Required for Step {{ currentChainOfAction.current_step }}:</h4>
                      <button @click="handlePausedStep('proceed')" class="btn-proceed">Process and Continue</button>
                      <button @click="handlePausedStep('reject')" class="btn-reject">Reject and Continue</button>
                      <button @click="handlePausedStep('end')" class="btn-end">End Step</button>
                    </div>
                 </div>
               </div>
               
             </div>
           </div>

           <!-- User input for paused steps -->
           <!-- <div v-if="isPausedForConsideration" class="paused-input-area">
             <h4>User Input Required for Step {{ currentChainOfAction.current_step }}:</h4>
             <textarea v-model="userInput" placeholder="Enter your message" id="i53dr-2-2"></textarea>
             <input type="file" ref="fileInput" @change="handleFileSelect" />
             <div class="uploaded-file-info" v-if="uploadedFile">
               Uploaded File: <a :href="uploadedFile.file_url" target="_blank">{{ uploadedFile.file_url }}</a>
             </div>
             <button @click="handlePausedStep('proceed')" class="btn-proceed">Process and Continue</button>
             <button @click="handlePausedStep('reject')" class="btn-reject">Reject and Continue</button>
             <button @click="handlePausedStep('end')" class="btn-end">End Step</button>
           </div> -->
           <button @click="stopChainExecution">Back to Conversation</button>
         </div>

         <!-- Original message display -->
         <div v-else-if="isConversationRoute" v-for="message in messages" :key="message.name" :class="['gjs-grid-column', message.is_user ? 'message-item-column-reverse' : 'message-item-column']">
           <div id="i6hvpi" class="gjs-grid-row message-item-row">
             <div id="i18c24" class="gjs-grid-column message-item-inner-column">
               <!-- Display sender -->
               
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

         <!-- Placeholder for empty conversation -->
         <div v-if="isConversationRoute && messages.length === 0 && !isLoading" class="empty-conversation-placeholder">
           <h2>Start a conversation by typing your message below.</h2>
         </div>
       </div>
       <!-- Input Area Section -->
       <div id="ijlkw5-2-2" class="gjs-grid-row">
         <div id="i41n78-2-2" class="gjs-grid-column">
           <div id="i9115-2-2" class="gjs-grid-row">
             <div id="i41td-2-2" class="gjs-grid-column">
                <!-- Buttons for paused chain of action -->
               <div v-if="isChainOfActionRoute && isPausedForConsideration" class="paused-input-area">
                 <h4>User Input Required for Step {{ currentChainOfAction.current_step }}:</h4>
                 <button @click="handlePausedStep('proceed')" class="btn-proceed">Process and Continue</button>
                 <button @click="handlePausedStep('reject')" class="btn-reject">Reject and Continue</button>
                 <button @click="handlePausedStep('end')" class="btn-end">End Step</button>
               </div>
               <!-- Text Area -->
               <textarea v-model="userInput" placeholder="Enter your message" id="i53dr-2-2"></textarea>
               <!-- Input Area Buttons Section -->
               <div id="input-area-buttons-row" class="gjs-grid-row">
                 <div id="input-area-actions-col" class="gjs-grid-column">
                   <!-- <button type="button" class="light-button">Action 1</button> -->
                   <!-- Replace Attach File button with icon -->
                   <!-- <button type="button" class="light-button"><i id="i5yawgf-2-2-4" class="fa-solid fa-lg fa-paperclip attach-icon" @click="openFileSelector"></i></button> -->
                   <input type="file" ref="fileInput" style="display:none" @change="handleFileSelect" />
                   <button type="button" class="light-button" @click="$refs.fileInput.click()">
                     Attach File <i id="i5yawgf-2-2-4" class="fa-solid fa-paperclip attach-icon"></i>
                   </button>
                   <div class="uploaded-file-info" v-if="uploadedFile">
                     Uploaded File: <a :href="uploadedFile.file_url" target="_blank">{{ uploadedFile.file_url }}</a>
                   </div>
                 </div>
                 <div id="input-area-send-button-col" class="gjs-grid-column">
                   <img id="iyb2zy-2-2" src="../assets/send_svgrepo_com.svg" @click="isChainOfActionRoute ? (isPausedForConsideration ? handlePausedStep('proceed') : executeChain()) : sendMessage()"/>
                 <span v-if="isLoading" class="loading-indicator">Sending...</span>
                 </div>
               </div>
               
             </div>
           </div>
         </div>
       </div>
     </div>

    <!-- Right Column (Tabs) -->
    <TabSection :active_index="0" />
  </div>
</template>

<script setup>
import ChatHistorySectionAlt from '../components/ChatHistorySectionAlt.vue';
import MobileHeader from '../components/MobileHeader.vue';
import TabSection from '../components/TabSection.vue';
import { useFrappeFetch } from "frappe-ui";
import { ref, onMounted, watch, onUnmounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { marked } from 'marked';
import { FileUploadHandler } from 'frappe-ui';
 
const route = useRoute();
const router = useRouter();
// Use a computed property or watch to determine if it's a conversation or chain of action route
const isConversationRoute = computed(() => route.name === 'conversation');
const isChainOfActionRoute = computed(() => route.name === 'chain-of-action-view');
 
const docName = ref(route.params.name); // Use a generic name for the document (conversation or chain of action)
 
// Fetch conversation data only if it's the conversation route
const { data: conversationData, error: conversationError, isFetching: isFetchingConversation, execute: fetchConversation } = useFrappeFetch(() => isConversationRoute.value ? `/api/resource/Conversation/${docName.value}` : null, {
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
const fetchData = async () => {
  try {
    if (isConversationRoute.value && docName.value) {
      await fetchConversation();
      console.log("Conversation Data fetched:", conversationData.value);
    } else if (isChainOfActionRoute.value && docName.value) {
       // Fetch Chain of Action details if it's the chain of action route
       const chainDetails = await fetchChainOfActionDetails(docName.value);
       if (chainDetails) {
         currentChainOfAction.value = chainDetails;
         executingChain.value = true; // Start executing the chain when viewed directly

         // Populate userInput and uploadedFile from chain details on initial load
         if (!isLoaded.value) {

           if(chainDetails.current_message) userInput.value = chainDetails.current_message;
           if(chainDetails.current_file_relative_url) uploadedFile.value = { file_url: chainDetails.current_file_relative_url };
           isLoaded.value = true;
         }

         // executeChain(); // Removed to prevent multiple calls
       } else {
         console.error(`Failed to fetch Chain of Action: ${docName.value}`);
         // Optionally show an error message to the user
       }
     }
   } catch (error) {
     console.error("Error fetching data in ConversationView:", error);
   }
 };
 
// Method to render markdown
const renderMarkdown = (text) => {
 return marked(text);
};
 
// Function to extract and parse the tool result array
const extractToolResult = (message) => {
  if (message && message.result) {
    try {
      const parsedMessageResult = JSON.parse(message.result);
      if (parsedMessageResult.previous_execution_context_summary) {
        const summary = parsedMessageResult.previous_execution_context_summary;
        // Use regex to extract the JSON array from the summary string
        // This regex is more robust to capture the entire array structure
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
                  // Handle non-array results
                  extractedData.push({
                    toolName: toolExecution.name,
                    rawResult: JSON.stringify(toolExecution.result, null, 2) // Stringify for display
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
      return null;
    }
  }
  return null;
};

// Function to open the file dialog (placeholder for frappe-ui implementation)
 
const handleFileUploadSuccess = (uploadedFiles) => {
 console.log("Files uploaded successfully:", uploadedFiles);
 // TODO: Process uploaded files response (e.g., get file URLs/names)
};
 
const handleFileUploadError = (error) => {
 console.error("Error uploading files:", error);
 // TODO: Show error to user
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
      // TODO: Process the upload result if needed
    } catch (error) {
      console.error("Upload failed:", error);
      // The onError handler will also be called, but this catches the promise rejection
    }
  }
};
 
const sendMessage = async () => {
  if (isLoading.value || (!userInput.value && !uploadedFile.value)) {
    // Don't send empty messages or if already loading
    return;
  }
 
  isLoading.value = true; // Start loading
 
  const payload = {
    user_input: userInput.value,
    doc_name: docName.value, // Use doc_name for the endpoint
    file_relative_url: uploadedFile.value ? uploadedFile.value.file_url : null,
    // new_conversation flag is handled by the backend endpoint logic
  };
 
  // Add user message to the UI immediately for better UX
  messages.value.push({
    sender: 'You', // Or get actual username
    message: userInput.value,
    timestamp: new Date().toISOString(),
    is_user: true,
  });
 
  // Clear input fields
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
    // Use the new endpoint
    const url = `/api/method/hrms_ai_agents.hr_ai_agents.doctype.conversation.conversation.send_routing_message_endpoint?${params.toString()}`;
 
    const { data, error, execute } = useFrappeFetch(url, {
      method: 'POST',
      immediate: false,
    });
    
    // Clear input fields immediately after sending
    // userInput.value = '';
    // uploadedFile.value = null;
 
    try {
      await execute();
 
      if (error.value) {
        console.error("Error invoking endpoint:", error.value);
        // Handle error, maybe show a message to the user
      } else if (data.value) {
        console.log("Endpoint response:", data.value);
        // The backend endpoint now handles adding the message and chain of action
        // We just need to refetch the conversation to update the UI
        fetchData();
      }
    } catch (unexpectedError) {
      console.error("Unexpected error during endpoint invocation:", unexpectedError);
      // Handle unexpected errors
    } finally {
      isLoading.value = false; // Stop loading
    }
  } catch (outerError) {
    console.error("Error in sendMessage function:", outerError);
    isLoading.value = false; // Ensure loading is stopped on error
    // Optionally, show an error message to the user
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
  // Navigate to the new chain of action route
  router.push({ name: 'chain-of-action-view', params: { name: chainName } });
};
 
const executeChain = async () => {
  console.log(currentChainOfAction.value);
  if (!currentChainOfAction.value) {
    console.error("No Chain of Action selected for execution.");
    return;
  }
 
  isLoading.value = true;
  isPausedForConsideration.value = false; // Ensure pause state is false before executing a step
 
  let currentStep = currentChainOfAction.value.current_step;
  const totalSteps = currentChainOfAction.value.actions.length;
 
  while (currentStep && currentStep <= totalSteps) {
    const currentAction = currentChainOfAction.value.actions[currentStep - 1];
 
    // Check for pause condition before executing the step
    if (currentAction && currentAction.pause_for_user_consideration && currentAction.status === "Executing") {
      isPausedForConsideration.value = true;
      isLoading.value = false; // Stop loading while waiting for user input
      console.log("Paused for user consideration at step:", currentStep);
      // The loop will pause here, waiting for handlePausedStep to be called
      return;
    }
 
    // Check if user input is required for the current step and if the input is empty
    if (currentAction && currentAction.pause_for_user_consideration && currentAction.status === "Executing" && !userInput.value) {
      isPausedForConsideration.value = true;
      isLoading.value = false; // Stop loading while waiting for user input
      console.log("Paused for user consideration at step:", currentStep, "User input is required.");
      return; // Exit the function, waiting for handlePausedStep
    }
 
    try {
      console.log(`Executing step ${currentStep}...`);
      // Construct URL with inline parameters
      const params = new URLSearchParams();
      params.append('doc_name', currentChainOfAction.value.name);
      // Use userInput for the message when executing a step
      if (userInput.value !== null && userInput.value !== undefined) {
        params.append('user_message', userInput.value);
      } else if (currentChainOfAction.value.current_message !== null && currentChainOfAction.value.current_message !== undefined) {
         // Fallback to current_message if userInput is empty, though userInput should be used for paused steps
         params.append('user_message', currentChainOfAction.value.current_message);
      }
 
      if (uploadedFile.value !== null && uploadedFile.value !== undefined) {
        params.append('file_relative_url', uploadedFile.value.file_url);
      } else if (currentChainOfAction.value.current_file_relative_url !== null && currentChainOfAction.value.current_file_relative_url !== undefined) {
        // Fallback to current_file_relative_url if uploadedFile is empty
        params.append('file_relative_url', currentChainOfAction.value.current_file_relative_url);
      }
      // allow_execute and rollback are not applicable for non-paused steps, so they remain null and are not added to params
 
      const url = `/api/method/hrms_ai_agents.hr_ai_agents.doctype.chain_of_action.chain_of_action.execute_step?${params.toString()}`;
 
      const response = await useFrappeFetch(url, {
        method: 'GET', // Keep POST method as it's an action
        immediate: false,
      }).execute();
 
      // const status = response.data.message.status;
      // const nextStep = response.data.message.next_step; // For rollback
 
      // Refetch the chain of action to get updated status and results
      const updatedChainDetails = await fetchChainOfActionDetails(currentChainOfAction.value.name);
      if (updatedChainDetails) {
        currentChainOfAction.value = updatedChainDetails;
        currentStep = updatedChainDetails.current_step; // Update currentStep based on refetched data
      } else {
         // If refetch fails, we might be in an inconsistent state.
         // Log an error and potentially stop the chain.
         console.error("Failed to refetch chain details after step execution.");
         executingChain.value = false;
         isLoading.value = false;
         break; // Exit the loop
       }
 
 
         // Check if the updated chain details indicate a pause for user consideration
         const updatedCurrentAction = updatedChainDetails.actions[currentStep - 1];
         if (updatedCurrentAction && updatedCurrentAction.pause_for_user_consideration && updatedCurrentAction.status === "Executing") {
           isPausedForConsideration.value = true;
           isLoading.value = false; // Stop loading while waiting for user input
           console.log("Paused for user consideration at step:", currentStep);
           break; // Exit the loop, waiting for handlePausedStep
         }
        //   else if (status === 'rolled_back') {
        //    console.log(`Rolled back to step ${nextStep}.`);
        //    // The loop will continue with the updated currentStep
        //  } else if (status === 'completed') {
        //    console.log('Chain of Action completed.');
        //    executingChain.value = false; // Stop execution
        //  } else if (status === 'failed') {
        //    console.error(`Chain of Action failed at step ${currentStep}.`);
        //    executingChain.value = false; // Stop execution
        //  } else if (status === 'not_started') {
        //    console.warn('Chain of Action not started.');
        //    executingChain.value = false; // Stop execution
        //  } else {
        //     // If status is 'executing' (for non-paused steps) or other non-breaking status, the loop will continue to the next step
        //     // currentStep is already updated from the refetch
        //  }
 
       } catch (error) {
         console.error("Error executing step:", error);
         executingChain.value = false; // Stop execution on error
         isLoading.value = false;
         break; // Exit the loop on error
       }
     }
 
     // After the loop finishes (either completed, failed, or broken out)
     if (!isPausedForConsideration.value) {
         isLoading.value = false; // Ensure loading is stopped if not paused
     }
   };
 
const handlePausedStep = async (action) => {
 
  if (!currentChainOfAction.value) {
    console.error("No Chain of Action selected for handling paused step.");
    return;
  }
 
  // Check if action is 'proceed' and user input is empty
  if (action === 'proceed' && !userInput.value) {
    alert("User input is required to proceed with this step.");
    isPausedForConsideration.value = true; // Keep input fields visible
    isLoading.value = false; // Stop loading
    return; // Prevent API call
  }
 
  isLoading.value = true;
  isPausedForConsideration.value = false; // Hide input fields while processing
 
  let allow_execute = null;
  let rollback = null;
 
  if (action === 'proceed') {
    allow_execute = true;
    rollback = true; // Proceed, no rollback
  } else if (action === 'reject') {
    allow_execute = false;
    rollback = true; // Reject, attempt rollback
  } else if (action === 'end') {
    allow_execute = false;
    rollback = false; // End step, no rollback
    executingChain.value = false; // Stop the chain execution
    isLoading.value = false;
  }
 
  try {
    console.log(`Handling paused step ${currentChainOfAction.value.current_step} with action: ${action}`);
    
    const params = new URLSearchParams();
    params.append('doc_name', currentChainOfAction.value.name);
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
      method: 'POST', // Keep POST method as it's an action
      immediate: false,
    }).execute();
 
    // const status = response.data.message.status;
    // const nextStep = response.data.message.next_step; // For rollback
 
    // Refetch the chain of action to get updated status and results
    const updatedChainDetails = await fetchChainOfActionDetails(currentChainOfAction.value.name);
    if (updatedChainDetails) {
      currentChainOfAction.value = updatedChainDetails;
    }
 
    // if (status === 'rolled_back') {
    //   console.log(`Rolled back to step ${nextStep}.`);
    //   // Continue execution from the new step
    //   executeChain();
    // } else if (status === 'completed') {
    //   console.log('Chain of Action completed.');
    //   executingChain.value = false; // Stop execution
    // } else if (status === 'failed') {
    //   console.error(`Chain of Action failed at step ${currentChainOfAction.value.current_step}.`);
    //   executingChain.value = false; // Stop execution
    // } else if (status === 'not_started') {
    //   console.warn('Chain of Action not started.');
    //   executingChain.value = false; // Stop execution
    // } else {
    //    // If status is 'paused_for_user_consideration' again or 'executing', continue execution
       
    // }
    executeChain();
 
  } catch (error) {
    console.error("Error handling paused step:", error);
    executingChain.value = false; // Stop execution on error
  } finally {
    isLoading.value = false; // Stop loading
    userInput.value = ''; // Clear user input
    uploadedFile.value = null; // Clear uploaded file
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
  } else {
    // Fallback if no conversation ID is found, e.g., go to a default conversation list or home
    console.warn("No conversation ID found for the current chain of action. Navigating to default.");
    // You might want to navigate to a list of conversations or a dashboard here
    // router.push({ name: 'conversation-list' }); // Example: if you have a conversation list route
    fetchData(); // Refetch data for the current view if no navigation occurs
  }
};
 
const startFetchingInterval = () => {
  // Clear any existing interval
  if (fetchInterval.value) {
    clearInterval(fetchInterval.value);
  }
  // Start a new interval to fetch data every 5 seconds
  fetchInterval.value = setInterval(() => {
    console.log("Fetching conversation data via interval...");
    fetchData();
  }, 5000); // Fetch every 5 seconds
};
 
onMounted(async () => {
  await fetchData(); // Wait for fetchData to complete
  startFetchingInterval(); // Start interval when component is mounted
 
  // Start chain execution if it's a chain of action route on mount
  if (isChainOfActionRoute.value && docName.value && userInput.value) {
    executeChain();
  }
});
 
onUnmounted(() => {
  // Clear the interval when the component is unmounted
  if (fetchInterval.value) {
    clearInterval(fetchInterval.value);
  }
});
 
watch(() => route.params.name, (newName) => {
  docName.value = newName; // Update docName with the new route parameter
  fetchData();
  // Decide whether to restart interval based on the new route
  if (isConversationRoute.value) {
    startFetchingInterval();
  } else {
    clearInterval(fetchInterval.value); // Stop interval for chain of action view
  }
});
 
 
watch(conversationData, async (newData) => {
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
              url: `http://172.28.15.17:8000/app/chain-of-action/${message.chain_of_action}`, // Construct URL
              description: chainOfActionDetails.description
            } : null
          });
        } else {
          fetchedMessages.push(message);
        }
      }
      messages.value = fetchedMessages;
    } else {
      messages.value = [];
    }
  } else {
    conversationDetails.value = null;
    messages.value = [];
  }
}, { immediate: true });
 
watch(conversationError, (newError) => {
  if (newError) {
    console.error("Error fetching conversation details:", newError);
  }
});
 
</script>
<style scoped>
/* Add styles for the message sender */
.message-sender {
  font-weight: bold;
  margin-bottom: 4px; /* Add some space between sender and message */
}
 
.chain-of-action {
  margin: 10px;
  padding: 12px;
  background-color: #f0f0f0;
  border-radius: 8px;
}
 
.chain-of-action h3 {
  margin-top: 0;
  margin-bottom: 8px;
}
 
.chain-of-action pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: monospace;
}
 
/* Add styles for the attach file icon */
.attach-icon {
  font-size: 24px; /* Increase icon size */
  cursor: pointer;
  margin-left: 8px; /* Space between Action 1 button and icon */
  vertical-align: middle; /* Align icon vertically */
}
 
/* Style for the loading indicator */
.loading-indicator {
  margin-left: 10px;
  font-style: italic;
  color: #888;
}
 
/* Style for the loading indicator */
 
.uploaded-file-info {
  margin: 5px;
}
 
.paused-input-area {
  border: 1px solid #ccc;
  padding: 15px;
  margin: 10px;
  border-radius: 8px;
  background-color: #f9f9f9;
}
 
.paused-input-area h4 {
  margin-top: 0;
  margin-bottom: 10px;
}
 
.paused-input-area textarea {
  width: 100%;
  min-height: 80px;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  margin-bottom: 10px;
}
 
.paused-input-area button {
  margin-right: 10px;
  padding: 8px 15px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
 
.paused-input-area .btn-proceed {
  background-color: #28a745; /* Green for proceed */
  color: white;
}
 
.paused-input-area .btn-proceed:hover {
  background-color: #218838;
}
 
.paused-input-area .btn-reject {
  background-color: #dc3545; /* Red for reject */
  color: white;
}
 
.paused-input-area .btn-reject:hover {
  background-color: #c82333;
}
 
.paused-input-area .btn-end {
  background-color: #6c757d; /* Gray for end */
  color: white;
}
 
.paused-input-area .btn-end:hover {
  background-color: #5a6268;
}

/* Styles for the tool result table */
.tool-result-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 10px;
  overflow-x: auto; /* Add horizontal scroll for overflow */
  display: block; /* Required for overflow to work on tables */
}

.tool-result-table th,
.tool-result-table td {
  border: 1px solid #ddd;
  padding: 8px;
  text-align: left;
}

.tool-result-table th {
  background-color: #f2f2f2;
  font-weight: bold;
}

.tool-result-table tr:nth-child(even) {
  background-color: #f9f9f9;
}

.empty-conversation-placeholder {
  text-align: center;
  padding: 20px;
  color: #888;
  font-style: italic;
  margin-top: 50px;
}
</style>