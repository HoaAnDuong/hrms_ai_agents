<template>
  <div id="i5od9-3" class="main-container gjs-grid-row">
    <!-- Left Column (Chat History Alt) -->
    <ChatHistorySectionAlt />

    <!-- Middle Column (Chat Section) -->
    <div id="ieme5" class="gjs-grid-column">
      <MobileHeader />
      <div id="ido8e1" class="gjs-grid-row">
        <div id="imwyil" class="gjs-grid-column">
          <button type="button" id="i6y6kk">Action 1</button>
        </div>
        <div id="inqlb5" class="gjs-grid-column">
          <button type="button" id="iupih2">Action 1</button>
        </div>
      </div>
      <!-- Input Area Section -->
      <div id="ijlkw5" class="gjs-grid-row">
        <div id="i41n78" class="gjs-grid-column">
          <h1 id="ifm4i"><span id="ik3yy">Welcome back</span></h1>
          <div id="i9115" class="gjs-grid-row">
            <div id="i41td" class="gjs-grid-column">
              <textarea v-model="userInput" placeholder="Enter your message..." id="i53dr"></textarea>
              <!-- Input Area Buttons Section -->
              <div id="input-area-buttons-row-2" class="gjs-grid-row">
                <div id="input-area-actions-col-2" class="gjs-grid-column">
                  <input type="file" ref="fileInput" style="display:none" @change="handleFileSelect" />
                  <button type="button" class="light-button" @click="$refs.fileInput.click()">
                     Attach File <i id="i5yawgf-2-2-4" class="fa-solid fa-paperclip attach-icon"></i>
                   </button>
                   <div class="uploaded-file-info" v-if="uploadedFile">
                     Uploaded File: <a :href="uploadedFile.file_url" target="_blank">{{ uploadedFile.file_url }}</a>
                   </div>
                </div>
                <div id="input-area-send-button-col-2" class="gjs-grid-column">
                  <img src="../assets/send_svgrepo_com.svg" id="iyb2zy" @click="createNewConversationAndSendMessage"/>
                  <span v-if="isLoading" class="loading-indicator">Sending...</span>
                </div>
              </div>
            </div>
          </div>
          <div id="i9zt5l" class="gjs-grid-row">
            <div id="i730jb" class="gjs-grid-column">
              <!-- <button type="button" id="iul597" class="button-light">Action 1</button>
              <button type="button" id="ibtpvh">Action 1</button> -->
            </div>
          </div>
        </div>
      </div>
      <div id="ido8e1-2-3-2" class="gjs-grid-row">
        <div id="imwyil-2-3-2" class="gjs-grid-column">
          <img id="i8j5k5-2-2" src="../assets/menu_svgrepo_com__2_.svg"/>
          <h1 id="i2cdk-2-2-2-2">AI Agent</h1>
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
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { FileUploadHandler } from 'frappe-ui';

const router = useRouter();

const userInput = ref('');
const uploadedFile = ref(null);
const isLoading = ref(false);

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

const createNewConversationAndSendMessage = async () => {
  if (isLoading.value || (!userInput.value && !uploadedFile.value)) {
    return;
  }

  isLoading.value = true;

  try {
    const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
    const headers = {
      'Accept': 'application/json',
      'Content-Type': 'application/json',
    };

    if (csrfToken) {
      headers['X-Frappe-CSRF-Token'] = csrfToken;
    }

    const userResponse = await fetch('/api/method/frappe.auth.get_logged_user', {
      method: 'GET',
      headers: headers,
    });

    if (!userResponse.ok) {
      throw new Error(`Failed to fetch logged-in user: ${userResponse.statusText}`);
    }
    const userData = await userResponse.json();
    const currentUser = userData.message;

    const createConversationResponse = await fetch('/api/resource/Conversation', {
      method: 'POST',
      headers: headers,
      body: JSON.stringify({
        title: 'New Chat',
        messages: [],
        user: currentUser
      }),
    });

    if (!createConversationResponse.ok) {
      let errorData = await createConversationResponse.json();
      throw new Error(errorData.message || `HTTP error! status: ${createConversationResponse.status}`);
    }

    const newConversationData = await createConversationResponse.json();
    const newConversationName = newConversationData.data.name;
    console.log("New conversation created:", newConversationName);

    const payload = {
      user_input: userInput.value,
      doc_name: newConversationName,
      file_relative_url: uploadedFile.value ? uploadedFile.value.file_url : null,
    };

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

    await execute();

    if (error.value) {
      console.error("Error invoking endpoint:", error.value);
    } else if (data.value) {
      console.log("Endpoint response:", data.value);
    }

    userInput.value = '';
    uploadedFile.value = null;

    router.push({ name: 'conversation', params: { name: newConversationName } });

  } catch (outerError) {
    console.error("Error in createNewConversationAndSendMessage function:", outerError);
    alert("Error starting new chat: " + outerError.message);
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.loading-indicator {
  margin-left: 10px;
  font-style: italic;
  color: #888;
}

.uploaded-file-info {
  margin: 5px;
}
</style>