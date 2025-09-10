frappe.ui.form.on('Conversation', {
    refresh: function(frm) {
        // Ensure the chat_html field exists
        if (!frm.fields_dict['chat_html']) {
            console.error("chat_html field not found on Conversation form.");
            return;
        }

        // Render the chat interface HTML
        frm.fields_dict['chat_html'].$wrapper.html(`
            <div class="chat-container">
                <div class="chat-messages" style="height: 400px; overflow-y: auto; border: 1px solid #ccc; padding: 10px;">
                    <!-- Messages will be loaded here -->
                </div>
                <div class="chat-input-area" style="display: flex; margin-top: 10px;">
                    <input type="text" class="form-control chat-message-input" placeholder="Type your message...">
                    <button class="btn btn-primary btn-send-message" style="margin-left: 5px;">Send</button>
                    <input type="file" class="chat-file-upload" style="display: none;">
                    <button class="btn btn-secondary btn-upload-file" style="margin-left: 5px;">Upload File</button>
                </div>
                <!-- Removed separate chain-of-action-area -->
            </div>
        `);

        // Load existing messages and chains of action
        load_conversation_data(frm);

        // Attach event listeners
        attach_event_listeners(frm);
    }
});

function load_conversation_data(frm) {
    const messageContainer = frm.fields_dict['chat_html'].$wrapper.find('.chat-messages');
    messageContainer.empty(); // Clear existing messages

    // Load messages
    if (frm.doc.messages && frm.doc.messages.length > 0) {
        frm.doc.messages.forEach(message => {
            // Display the message and potentially the embedded chain
            display_message(message, messageContainer, frm);
        });
    } else {
        messageContainer.html('<div class="text-muted">Start a new conversation...</div>');
    }
    // Removed logic for loading chain in separate area
}

function display_message(message, container, frm) { // Added frm parameter
    const messageClass = message.sender === 'User' ? 'user-message' : (message.sender === 'AI' ? 'ai-message' : 'system-message');
    const messageElement = $(`
        <div class="message ${messageClass}">
            <strong>${message.sender}:</strong> ${frappe.utils.escape_html(message.message)}
        </div>
    `);
    container.append(messageElement);

    // If the message has a linked Chain of Action, fetch and display it embedded
    if (message.chain_of_action) {
        frappe.db.get_doc('Chain of Action', message.chain_of_action)
            .then(chain_doc => {
                const chainHtml = render_chain_of_action_html(chain_doc, frm); // Pass frm
                messageElement.append(chainHtml); // Append inside the message div
                // Scroll to bottom after adding the chain
                container.scrollTop(container[0].scrollHeight);
            })
            .catch(error => {
                console.error("Error fetching linked Chain of Action:", error);
                messageElement.append(`<div class="text-danger" style="margin-top: 10px; font-size: 0.9em;">Error loading Chain of Action: ${error.message}</div>`);
                // Scroll to bottom after adding error
                container.scrollTop(container[0].scrollHeight);
            });
    } else {
        // Scroll to bottom if no chain is linked
        container.scrollTop(container[0].scrollHeight);
    }
}

// Removed display_chain_of_action function

// Helper function to render Chain of Action HTML for embedding
function render_chain_of_action_html(chain_doc, frm) { // Added frm parameter
    let html = `
        <div class="chain-of-action-embedded" data-chain="${chain_doc.name}">
            <div class="chain-header">
                <strong>Chain of Action:</strong> ${chain_doc.status}
            </div>
            ${chain_doc.description ? `<div class="chain-description">${frappe.utils.escape_html(chain_doc.description)}</div>` : ''}
            <ul class="chain-steps-list">
                <!-- Steps will be added here -->
            </ul>
        </div>
    `;

    const tempDiv = $('<div>').html(html); // Use a temporary div to find the steps list

    const stepsList = tempDiv.find('.chain-steps-list');

    if (chain_doc.actions && chain_doc.actions.length > 0) {
        chain_doc.actions.forEach(action => {
            let details = {};
            try {
                details = JSON.parse(action.details || '{}');
            } catch (e) {
                console.error("Failed to parse action details JSON:", action.details, e);
                details = { error: "Invalid JSON details" };
            }

            let stepHtml = `
                <li class="chain-step-item">
                    <div class="step-header">
                        <strong>Step ${action.step_number}:</strong> ${action.action_type}
                        <span class="step-status">(${action.status})</span>
                    </div>
            `;

            // Add logic for clarification question or agent buttons
            if (details.type === 'clarification') {
                 // Display the question from details.question
                 if (details.question) {
                      stepHtml += `<div class="step-question">Question: ${frappe.utils.escape_html(details.question)}</div>`;
                 }
            } else if (action.action_type && action.action_type.startsWith('agent:')) {
                 const agentCode = action.action_type.substring('agent:'.length);
                 // Add buttons for clarify, plan, qa modes
                 stepHtml += `
                    <div class="agent-mode-buttons" data-agent-code="${agentCode}" data-step="${action.step_number}" data-chain="${chain_doc.name}">
                        <strong>Execute Agent in Mode:</strong>
                        <button class="btn btn-xs btn-default btn-execute-agent-mode" data-mode="clarify">Clarify</button>
                        <button class="btn btn-xs btn-default btn-execute-agent-mode" data-mode="plan">Plan</button>
                        <button class="btn btn-xs btn-default btn-execute-agent-mode" data-mode="qa">QA</button>
                    </div>
                 `;
            }


            // Always display details if available
            if (Object.keys(details).length > 0) {
                 stepHtml += `<div class="step-details-json">Details: <pre class="chain-step-details">${frappe.utils.escape_html(JSON.stringify(details, null, 2))}</pre></div>`;
            } else if (action.details) {
                 // Fallback if details couldn't be parsed as JSON but exist
                 stepHtml += `<div class="step-details-error text-warning">Raw Details: ${frappe.utils.escape_html(action.details)}</div>`;
            }

            // Display specific results based on type and available fields
            let resultDisplayed = false;

            // Clarification Result (Question or User Response)
            // Check clarify_result first, as it holds the question when pending and answer when completed
            if (action.clarify_result) {
                 stepHtml += `<div class="step-clarify-result">Clarification: <pre class="chain-step-details">${frappe.utils.escape_html(action.clarify_result)}</pre></div>`;
                 resultDisplayed = true;
            }

            // Plan Result
            if (action.plan_result) {
                 stepHtml += `<div class="step-plan-result">Plan Result: <pre class="chain-step-details">${frappe.utils.escape_html(action.plan_result)}</pre></div>`;
                 resultDisplayed = true;
            }

            // QA Result
            if (action.qa_result) {
                 stepHtml += `<div class="step-qa-result">QA Result: <pre class="chain-step-details">${frappe.utils.escape_html(action.qa_result)}</pre></div>`;
                 resultDisplayed = true;
            }

            // General Result (for tools or other cases) if no specific result was displayed
            // Also display general result if status is Failed, as error is stored there
            if ((!resultDisplayed && action.result) || (action.status === 'Failed' && action.result)) {
                 let resultDisplay = action.result;
                 try {
                     // Attempt to parse result if it looks like JSON
                     const resultJson = JSON.parse(action.result);
                     // If it's a simple value or a small object/array, display as JSON string
                     if (typeof resultJson !== 'object' || resultJson === null || Object.keys(resultJson).length < 5) { // Heuristic for "small"
                          resultDisplay = JSON.stringify(resultJson, null, 2);
                     } else {
                          // For larger objects, display full JSON for now
                          resultDisplay = JSON.stringify(resultJson, null, 2);
                     }
                 } catch (e) {
                     // Not JSON, display as plain text
                     resultDisplay = frappe.utils.escape_html(action.result);
                 }
                 stepHtml += `<div class="step-result">Result: <pre class="chain-step-details">${resultDisplay}</pre></div>`;
                 resultDisplayed = true; // Mark as displayed
            }

            // Display Error if status is Failed (redundant if error is in result, but kept for clarity)
            // if (action.status === 'Failed' && action.result) {
            //      stepHtml += `<div class="step-error text-danger">Error: ${frappe.utils.escape_html(action.result)}</div>`;
            // } else
            if (action.status === 'Executing') {
                 stepHtml += `<div class="step-status-info text-info">Status: Executing...</div>`;
            }


            // Add buttons based on status and type
            if (action.status === 'Pending' && details.type === 'clarification') {
                 // Show clarification input and submit button for pending clarification steps
                 stepHtml += `
                    <div class="clarification-input-area">
                        <input type="text" class="form-control clarification-response-input form-control-sm" placeholder="Your response...">
                        <button class="btn btn-sm btn-primary btn-submit-clarification" data-step="${action.step_number}">Submit Clarification</button>
                    </div>
                 `;
            } else if (action.status === 'Pending' || action.status === 'Failed') {
                 // Show Execute button for pending or failed steps (excluding pending clarification)
                 stepHtml += `
                    <button class="btn btn-sm btn-success btn-execute-step" data-step="${action.step_number}" data-chain="${chain_doc.name}">Execute Step</button>
                 `;
            }
            // No button for Completed or Executing steps

            stepHtml += `</li>`;
            stepsList.append(stepHtml);
        });
    } else {
        stepsList.append('<li class="chain-step-item text-muted">No steps defined for this chain.</li>');
    }

    return tempDiv.html(); // Return the generated HTML string
}


function attach_event_listeners(frm) {
    const wrapper = frm.fields_dict['chat_html'].$wrapper;

    // Send message button click
    wrapper.find('.btn-send-message').off('click').on('click', () => {
        send_message(frm);
    });

    // Send message on Enter key in input field
    wrapper.find('.chat-message-input').off('keypress').on('keypress', (e) => {
        if (e.which == 13) { // Enter key
            e.preventDefault(); // Prevent default form submission
            send_message(frm);
        }
    });

    // Upload file button click
    wrapper.find('.btn-upload-file').off('click').on('click', () => {
        wrapper.find('.chat-file-upload').click(); // Trigger the hidden file input click
    });

    // File input change (when a file is selected)
    wrapper.find('.chat-file-upload').off('change').on('change', (e) => {
        handle_file_selection(e.target.files[0], frm);
    });

    // Execute step button click (Delegated event listener on chat messages container)
    wrapper.find('.chat-messages').off('click', '.btn-execute-step').on('click', '.btn-execute-step', function() {
        const stepNumber = $(this).data('step');
        const chainName = $(this).data('chain');
        execute_chain_step(frm, chainName, stepNumber);
    });

    // Submit Clarification button click (Delegated event listener on chat messages container)
     wrapper.find('.chat-messages').off('click', '.btn-submit-clarification').on('click', '.btn-submit-clarification', function() {
        const stepNumber = $(this).data('step');
        // Find the closest embedded chain container to get the chain name
        const chainContainer = $(this).closest('.chain-of-action-embedded');
        const chainName = chainContainer.data('chain');
        const clarificationInput = $(this).siblings('.clarification-response-input');
        const userResponse = clarificationInput.val();

        if (userResponse) {
            execute_chain_step(frm, chainName, stepNumber, userResponse);
        } else {
            frappe.msgprint(__('Please provide a response for clarification.'));
        }
    });

    // Execute Agent Mode button click (Delegated event listener)
    wrapper.find('.chat-messages').off('click', '.btn-execute-agent-mode').on('click', '.btn-execute-agent-mode', function() {
        const stepNumber = $(this).closest('.agent-mode-buttons').data('step');
        const chainName = $(this).closest('.agent-mode-buttons').data('chain');
        const mode = $(this).data('mode');
        console.log(`Executing step ${stepNumber} of chain ${chainName} in mode: ${mode}`);
        // Call execute_chain_step with the specified mode
        execute_chain_step(frm, chainName, stepNumber, null, mode); // Pass mode as the 4th argument
    });
}

function send_message(frm) {
    const messageInput = frm.fields_dict['chat_html'].$wrapper.find('.chat-message-input');
    const message = messageInput.val().trim();
    const messageContainer = frm.fields_dict['chat_html'].$wrapper.find('.chat-messages');

    if (message) {
        // Display user message immediately
        display_message({ sender: 'User', message: message }, messageContainer, frm); // Pass frm

        // Clear input field
        messageInput.val('');

        // Show a loading indicator for AI response
        const loadingMessage = { sender: 'AI', message: 'AI is generating Chain of Action...' };
        display_message(loadingMessage, messageContainer, frm); // Display loading message, Pass frm

        frappe.call({
            method: "hrms_ai_agents.api.request_chain_of_action_plan",
            args: {
                message: message,
                session_id: frm.doc.name, // Pass the current conversation name as session_id
                new_conversation: frm.is_new() // Indicate if it's a new conversation
            },
            callback: function(r) {
                // Remove loading message
                messageContainer.find('.message:last').remove();

                if (r.message) {
                    // Display AI response
                    // The API response for plan includes the plan_id, which is the name of the created Chain of Action doc.
                    // We need to pass this plan_id to display_message so it can fetch and embed the chain.
                    display_message({
                        sender: 'AI',
                        message: r.message.reply,
                        chain_of_action: r.message.plan_id // Pass the plan_id here
                    }, messageContainer, frm); // Pass frm


                    // Update the form document with the new messages and potentially the chain of action link
                    // This is important so load_conversation_data can pick it up on refresh
                    if (r.message.session_id && r.message.session_id !== frm.doc.name) {
                         // If a new conversation was created, update the form's docname
                         frm.set_value('name', r.message.session_id);
                         frm.refresh_header_and_toolbar(); // Update URL and title
                    }

                    // Reload the form to get the latest messages and potentially the linked Chain of Action
                    // This reload might be redundant now that display_message fetches the chain directly,
                    // but it ensures the form document is up-to-date. Let's keep it for now.
                    frm.reload_doc()
                        .then(() => {
                             console.log("Form reloaded after sending message.");
                        })
                        .catch(error => {
                             console.error("Error reloading form after sending message:", error);
                             frappe.msgprint({ title: __('Error'), indicator: 'red', message: __('Failed to refresh conversation data.')});
                        });


                } else if (r.exc) {
                    frappe.msgprint({ title: __('Error'), indicator: 'red', message: __('Error sending message: ') + (r.exc || 'Unknown error') });
                    display_message({ sender: 'AI', message: 'Error processing your request.' }, messageContainer, frm); // Pass frm
                }
            },
            error: function(err) {
                 // Remove loading message
                 messageContainer.find('.message:last').remove();
                 frappe.msgprint({ title: __('Network Error'), indicator: 'red', message: __('Failed to send message.') });
                 display_message({ sender: 'AI', message: 'Network error. Could not send message.' }, messageContainer, frm); // Pass frm
            }
        });
    }
}

function execute_chain_step(frm, chainName, stepNumber, userResponse = null, mode = null) { // Added mode parameter with default null
    console.log(`Executing step ${stepNumber} of chain ${chainName}` + (mode ? ` in mode: ${mode}` : '')); // Log mode if present

    // Find the specific step in the displayed chain and update its status to Executing
    // Select from the chat messages container now
    const messageContainer = frm.fields_dict['chat_html'].$wrapper.find('.chat-messages');
    const stepElement = messageContainer.find(`.chain-of-action-embedded[data-chain="${chainName}"] .chain-steps-list .chain-step-item:has(button[data-step="${stepNumber}"])`);
    const agentModeButtonsArea = stepElement.find('.agent-mode-buttons'); // Find the agent mode buttons container

    if (stepElement.length) {
        // Add a loading indicator near the buttons
        if (agentModeButtonsArea.length) {
             agentModeButtonsArea.append('<span class="executing-indicator agent-loading-indicator" style="margin-left: 10px;"><i class="fa fa-spinner fa-spin"></i> Executing...</span>');
             agentModeButtonsArea.find('.btn-execute-agent-mode').prop('disabled', true); // Disable agent mode buttons
        } else {
             // Fallback for other execute buttons (like the main execute step button)
             stepElement.append('<span class="executing-indicator" style="margin-left: 10px;"><i class="fa fa-spinner fa-spin"></i> Executing...</span>');
             stepElement.find('.btn-execute-step').prop('disabled', true); // Disable button during execution
             stepElement.find('.btn-submit-clarification').prop('disabled', true); // Disable clarification button
             stepElement.find('.clarification-response-input').prop('disabled', true); // Disable clarification input
        }
    }


    frappe.call({
        method: "hrms_ai_agents.api.execute_step_in_chain",
        args: {
            chain_of_action_doc_name: chainName,
            step_number_to_execute: stepNumber,
            user_response: userResponse, // Pass user response if available
            mode: mode // Pass the mode parameter
        },
        callback: function(r) {
            // Remove executing indicator
            if (stepElement.length) {
                 stepElement.find('.executing-indicator').remove();
                 stepElement.find('.agent-loading-indicator').remove(); // Remove agent specific indicator
                 // Buttons will be re-rendered on reload, no need to re-enable here
            }


            if (r.message) {
                frappe.msgprint({ title: __('Step Execution'), indicator: 'green', message: r.message.message });

                // Reload the form to get the updated Chain of Action and conversation messages
                frm.reload_doc()
                    .then(() => {
                         console.log("Form reloaded after executing step.");
                         // load_conversation_data will be called by refresh event
                    })
                    .catch(error => {
                         console.error("Error reloading form after executing step:", error);
                         frappe.msgprint({ title: __('Error'), indicator: 'red', message: __('Failed to refresh conversation data after step execution.')});
                    });

            } else if (r.exc) {
                frappe.msgprint({ title: __('Error'), indicator: 'red', message: __('Error executing step: ') + (r.exc || 'Unknown error') });
                 // Reload the form to show the failed status
                 frm.reload_doc();
            }
        },
        error: function(err) {
             // Remove executing indicator
             if (stepElement.length) {
                 stepElement.find('.executing-indicator').remove();
                 stepElement.find('.agent-loading-indicator').remove(); // Remove agent specific indicator
                 // Buttons will be re-rendered on reload, no need to re-enable here
             }
             frappe.msgprint({ title: __('Network Error'), indicator: 'red', message: __('Failed to execute step.') });
             // Reload the form to show potential network error status
             frm.reload_doc();
        }
    });
}

function handle_file_selection(file, frm) {
    if (!file) {
        return;
    }

    console.log(`Selected file: ${file.name}, type: ${file.type}, size: ${file.size} bytes`);

    const reader = new FileReader();

    reader.onload = function(e) {
        const fileContent = e.target.result; // This will be a Data URL (base64 for text files, etc.)
        // For sending to the server, we likely need the base64 part if it's a Data URL
        const base64Content = fileContent.split(',')[1]; // Get base64 part after comma

        // Display a message indicating upload is in progress
        const messageContainer = frm.fields_dict['chat_html'].$wrapper.find('.chat-messages');
        display_message({ sender: 'System', message: `Uploading file: ${file.name}...` }, messageContainer, frm); // Pass frm


        frappe.call({
            method: "hrms_ai_agents.api.handle_file_upload",
            args: {
                file_name: file.name,
                file_content: base64Content, // Send base64 content
                session_id: frm.doc.name // Pass current conversation name
            },
            callback: function(r) {
                 // Remove the "Uploading file..." message or update it
                 // A simpler approach for now is to just add a new message based on the result
                 // In a real app, you might update the status of the upload message.

                if (r.message && r.message.status === 'success') {
                    frappe.msgprint({ title: __('File Upload'), indicator: 'green', message: r.message.message });
                    // The API already adds a system message to the conversation,
                    // so reloading the doc will show it.
                    frm.reload_doc();

                } else if (r.message && r.message.status === 'error') {
                    frappe.msgprint({ title: __('File Upload Error'), indicator: 'red', message: r.message.message + (r.message.error ? `: ${r.message.error}` : '') });
                     // Reload the doc to show the error message added by the API
                     frm.reload_doc();
                } else if (r.exc) {
                    frappe.msgprint({ title: __('Server Error'), indicator: 'red', message: __('Error uploading file: ') + (r.exc || 'Unknown error') });
                     // Reload the doc to show the error message added by the API
                     frm.reload_doc();
                }
            },
            error: function(err) {
                 frappe.msgprint({ title: __('Network Error'), indicator: 'red', message: __('Failed to upload file.') });
                 // Reload the doc to show the network error message added by the API
                 frm.reload_doc();
            }
        });
    };

    reader.onerror = function(error) {
        console.error("FileReader error:", error);
        frappe.msgprint({ title: __('File Read Error'), indicator: 'red', message: __('Error reading file.') });
    };

    // Read the file as Data URL (base64)
    reader.readAsDataURL(file);
}

// Add some basic CSS for chat messages and embedded chain
const style = document.createElement('style');
style.innerHTML = `
.chat-container .message {
    margin-bottom: 10px;
    padding: 8px 12px;
    border-radius: 5px;
    max-width: 80%;
    word-wrap: break-word;
}

.chat-container .user-message {
    background-color: #e9ecef;
    align-self: flex-end;
    margin-left: auto;
}

.chat-container .ai-message {
    background-color: #d4edda;
    align-self: flex-start;
    margin-right: auto;
}

.chat-container .system-message {
    background-color: #fff3cd;
    align-self: center;
    margin: 0 auto;
    text-align: center;
    font-style: italic;
}

/* Embedded Chain of Action Styling */
.chat-container .chain-of-action-embedded {
    margin-top: 10px;
    padding: 8px; /* Smaller padding */
    border: 1px solid #d3d3d3; /* Lighter border */
    border-radius: 5px;
    background-color: #f8f9fa; /* Light background */
    font-size: 0.9em; /* Smaller font size */
    max-width: 100%; /* Take full width of message bubble */
    box-sizing: border-box; /* Include padding and border in element's total width */
}

.chat-container .chain-header {
    font-weight: bold;
    margin-bottom: 5px;
    font-size: 1em;
}

.chat-container .chain-description {
    margin-bottom: 8px; /* Smaller margin */
    font-style: italic;
    color: #555;
    font-size: 0.9em;
}

.chat-container .chain-steps-list {
    list-style: none;
    padding: 0;
    margin: 0;
}

.chat-container .chain-step-item {
    margin-bottom: 6px; /* Smaller margin */
    padding: 6px; /* Smaller padding */
    border: 1px solid #eee;
    border-radius: 4px;
    background-color: #fff;
    font-size: 0.9em;
}

.chat-container .chain-step-item:last-child {
    margin-bottom: 0;
}

.chat-container .step-header {
    margin-bottom: 3px;
}

.chat-container .step-status {
    font-weight: normal;
    color: #6c757d;
}

.chat-container .step-result {
    margin-top: 3px;
    font-size: 0.9em;
    color: #333;
}

.chat-container .step-question {
    margin-top: 3px;
    font-weight: bold;
    color: #0056b3; /* A distinct color for questions */
}

.chat-container .step-user-response {
    margin-top: 3px;
    font-style: italic;
    color: #28a745; /* A distinct color for user responses */
}


.chat-container .step-details-json {
     margin-top: 3px;
}

.chat-container .chain-step-details {
    font-size: 0.8em;
    color: #333;
    background-color: #f1f1f1;
    padding: 5px;
    border-radius: 3px;
    white-space: pre-wrap; /* Preserve formatting */
    word-break: break-all; /* Break long words */
    max-height: 100px; /* Limit height */
    overflow-y: auto; /* Add scroll if needed */
}

.chat-container .step-details-error {
     margin-top: 3px;
     font-size: 0.9em;
}


.chat-container .clarification-input-area {
    display: flex;
    gap: 5px;
    align-items: center;
    margin-top: 5px;
}

.chat-container .clarification-input-area .form-control-sm {
    height: calc(1.5em + .5rem + 2px);
    padding: .25rem .5rem;
    font-size: .875rem;
    border-radius: .2rem;
}

.chat-container .btn-sm {
    padding: .25rem .5rem;
    font-size: .875rem;
    line-height: 1.5;
    border-radius: .2rem;
}
`;

style.innerHTML += `
.chat-container .agent-mode-buttons {
    margin-top: 5px;
    margin-bottom: 5px;
    padding: 5px;
    border: 1px dashed #ccc;
    border-radius: 4px;
    background-color: #f0f0f0;
    font-size: 0.85em;
}

.chat-container .agent-mode-buttons strong {
    margin-right: 5px;
}

.chat-container .agent-mode-buttons .btn-xs {
    padding: .1rem .4rem; /* Smaller padding */
    font-size: .75rem; /* Smaller font */
    line-height: 1.5;
    border-radius: .2rem;
    margin-right: 3px; /* Space between buttons */
}

.chat-container .step-question {
    margin-top: 3px;
    font-weight: bold;
    color: #0056b3; /* A distinct color for questions */
}
`;

document.head.appendChild(style);