frappe.ui.form.on('Conversation', {
    refresh: function(frm) {
        if (frm.doc.chat_html) {
            // Clear existing HTML content if any
            // Clear existing HTML content if any (optional, but good practice)
            frm.fields_dict['chat_html'].$wrapper.empty();
            // Render the static HTML structure into the field's wrapper using the correct method
            frm.fields_dict['chat_html'].$wrapper.html(custom_chat_html_content);
            
            // Call the function to set up event listeners and load messages
            render_chat_interface(frm);
        }
    },
    // Define the static HTML content for the chat interface
    custom_chat_html_content: `
        <div id="chat-container" style="height: 500px; border: 1px solid #d1d8dd; overflow-y: auto; padding: 10px;">
            <!-- Chat messages and Chain of Action displays will be appended here -->
        </div>
        <div style="margin-top: 10px;">
            <input type="file" id="file-upload" class="form-control-file">
            <button id="upload-button" class="btn btn-secondary btn-sm" style="margin-top: 5px;">Upload File</button>
        </div>
        <div style="display: flex; margin-top: 10px;">
            <!-- Placeholder for Chain of Action display -->
            <div id="chain-of-action-container" style="margin-top: 15px; border-top: 1px solid #d1d8dd; padding-top: 10px; width: 100%;">
            </div>
            <input type="text" id="chat-input" class="form-control" placeholder="Type your message..." style="flex-grow: 1; margin-right: 10px;">
            <button id="send-button" class="btn btn-primary">Send</button>
        </div>
    `
});

function render_chat_interface(frm) {
    const chatContainer = $('#chat-container');
    const chatInput = $('#chat-input');
    const sendButton = $('#send-button');
    const fileUpload = $('#file-upload');
    const uploadButton = $('#upload-button');

    // Load existing messages if any (from frm.doc.messages)
    if (frm.doc.messages && frm.doc.messages.length > 0) {
        frm.doc.messages.forEach(msg => {
            append_message(chatContainer, msg.sender, msg.content, msg.timestamp);
        });
    }

    sendButton.on('click', function() {
        const messageText = chatInput.val();
        if (messageText.trim() === '') {
            return;
        }
        append_message(chatContainer, 'User', messageText, new Date().toISOString());
        chatInput.val('');

        frappe.call({
            method: 'hrms_ai_agents.hrms_ai_agents.api.request_chain_of_action_plan',
            args: {
                message: messageText,
                session_id: frm.doc.session_id,
                new_conversation: frm.doc.__islocal // True if it's a new document
            },
            callback: function(r) {
                if (r.message) {
                    // r.message should contain the chain_of_action_doc_name and the first action
                    console.log("Chain of Action Plan Response:", r.message);
                    handle_chain_of_action_response(frm, chatContainer, r.message);
                } else {
                    append_message(chatContainer, 'System', 'Error: Could not get a response.', new Date().toISOString());
                    frappe.msgprint(__('Error processing your request. Please try again.'));
                }
            },
            error: function(r) {
                append_message(chatContainer, 'System', 'Error: API call failed.', new Date().toISOString());
                frappe.msgprint(__('API call failed. Check console for details.'));
                console.error(r);
            }
        });
    });

    uploadButton.on('click', function() {
        const file = fileUpload[0].files[0];
        if (!file) {
            frappe.msgprint(__('Please select a file to upload.'));
            return;
        }

        const reader = new FileReader();
        reader.onload = function(e) {
            const file_content = e.target.result.split(',')[1]; // Base64 content
            frappe.call({
                method: 'hrms_ai_agents.hrms_ai_agents.api.handle_file_upload', // Assuming this API endpoint exists
                args: {
                    file_name: file.name,
                    file_content: file_content,
                    session_id: frm.doc.session_id,
                    // Potentially other args needed by hr_information_management_agent
                },
                callback: function(r) {
                    if (r.message && r.message.status === 'success') {
                        append_message(chatContainer, 'System', `File "${file.name}" uploaded successfully. ${r.message.info || ''}`, new Date().toISOString());
                        frappe.show_alert({ message: __('File uploaded successfully.'), indicator: 'green' });
                    } else {
                        append_message(chatContainer, 'System', `Error uploading file "${file.name}". ${r.message.error || ''}`, new Date().toISOString());
                        frappe.msgprint(__('Error uploading file. ') + (r.message.error || 'Unknown error.'));
                    }
                },
                error: function(r) {
                    append_message(chatContainer, 'System', `Error uploading file "${file.name}". API call failed.`, new Date().toISOString());
                    frappe.msgprint(__('File upload API call failed.'));
                    console.error(r);
                }
            });
        };
        reader.readAsDataURL(file);
        fileUpload.val(''); // Clear the file input
    });
}

function handle_chain_of_action_response(frm, chatContainer, response) {
    // response is expected to be the result from request_chain_of_action_plan
    // It should contain chain_of_action_doc_name and the plan (or first step)
    const chain_of_action_doc_name = response.chain_of_action_doc_name;
    const plan = response.plan; // Assuming the API returns the plan directly or the first step

    if (!chain_of_action_doc_name || !plan) {
        append_message(chatContainer, 'System', 'Error: Invalid response from server.', new Date().toISOString());
        return;
    }

    // Store chain_of_action_doc_name for subsequent calls
    frm.doc.current_chain_of_action_doc_name = chain_of_action_doc_name;
    frm.doc.current_chain_of_action_plan = plan;
    frm.doc.current_step_index = 0;

    execute_next_step(frm, chatContainer);
}

function execute_next_step(frm, chatContainer) {
    const plan = frm.doc.current_chain_of_action_plan;
    const step_index = frm.doc.current_step_index;

    if (step_index >= plan.length) {
        append_message(chatContainer, 'System', 'All actions completed.', new Date().toISOString());
        // Optionally, clear current_chain_of_action_doc_name etc.
        return;
    }

    const step = plan[step_index];
    append_message(chatContainer, 'System', `Executing step ${step_index + 1}: ${step.type} ${step.name || ''}`, new Date().toISOString());

    if (step.type === 'clarification') {
        append_message(chatContainer, 'AI', step.question, new Date().toISOString());
        // Wait for user input. The next sendButton click will be the user_response.
        // We need a way to pass this user_response to the execute_step_in_chain for the clarification.
        // For now, let's assume the next message sent by user is the response.
        // The execute_step_in_chain should handle this.
        // We might need to set a flag like `waiting_for_clarification_response = true`
        frm.doc.waiting_for_clarification_response_to_step = step_index;

    } else if (step.type === 'agent' || step.type === 'tool') {
        frappe.call({
            method: 'hrms_ai_agents.hrms_ai_agents.api.execute_step_in_chain',
            args: {
                chain_of_action_doc_name: frm.doc.current_chain_of_action_doc_name,
                step_number_to_execute: step_index,
                user_response: null // Will be populated if it's a response to clarification
            },
            callback: function(r) {
                if (r.message && r.message.status === 'success') {
                    append_message(chatContainer, 'System', `Step ${step_index + 1} executed. Output: ${JSON.stringify(r.message.output)}`, new Date().toISOString());
                    frm.doc.current_step_index++;
                    execute_next_step(frm, chatContainer);
                } else if (r.message && r.message.status === 'clarification_completed') {
                    append_message(chatContainer, 'System', `Clarification processed. ${r.message.info || ''}`, new Date().toISOString());
                    // The AI might have responded after clarification, or we proceed to next step.
                    // For now, assume AI response is handled by the execute_step itself or we move to next step.
                    if (r.message.ai_response) {
                         append_message(chatContainer, 'AI', r.message.ai_response, new Date().toISOString());
                    }
                    frm.doc.current_step_index++; // Move to the step *after* clarification
                    execute_next_step(frm, chatContainer);
                }
                else {
                    append_message(chatContainer, 'System', `Error executing step ${step_index + 1}: ${r.message.error || 'Unknown error'}`, new Date().toISOString());
                    // Handle retry for agent plan/qa
                    if ((step.type === 'agent' && (step.input.mode === 'plan' || step.input.mode === 'qa')) && r.message.error) {
                        // Offer retry button
                        const retryButton = $(`<button class="btn btn-warning btn-xs">Retry Step ${step_index + 1}</button>`);
                        retryButton.on('click', function() {
                            // Prompt for additional context or just retry
                            frappe.prompt(
                                [{fieldname: 'previous_error_context', fieldtype: 'Small Text', label: 'Additional Context (Optional)', default: r.message.error}],
                                function(values) {
                                    retry_step(frm, chatContainer, step_index, values.previous_error_context);
                                },
                                `Retry Step ${step_index + 1}`,
                                'Retry'
                            );
                            $(this).remove(); // Remove retry button after click
                        });
                        chatContainer.append(retryButton);
                    }
                }
            },
            error: function(r_err) {
                append_message(chatContainer, 'System', `API Error executing step ${step_index + 1}.`, new Date().toISOString());
                console.error(r_err);
            }
        });
    } else {
        append_message(chatContainer, 'System', `Unknown step type: ${step.type}`, new Date().toISOString());
        frm.doc.current_step_index++;
        execute_next_step(frm, chatContainer);
    }
}

function retry_step(frm, chatContainer, step_index, previous_error_context) {
    append_message(chatContainer, 'System', `Retrying step ${step_index + 1} with additional context...`, new Date().toISOString());
    frappe.call({
        method: 'hrms_ai_agents.hrms_ai_agents.api.execute_step_in_chain',
        args: {
            chain_of_action_doc_name: frm.doc.current_chain_of_action_doc_name,
            step_number_to_execute: step_index,
            user_response: null, // Or pass context if it's for clarification
            previous_error_context: previous_error_context
        },
        callback: function(r) {
            // Same callback logic as in execute_next_step
            if (r.message && r.message.status === 'success') {
                append_message(chatContainer, 'System', `Step ${step_index + 1} (Retry) executed. Output: ${JSON.stringify(r.message.output)}`, new Date().toISOString());
                frm.doc.current_step_index++; // On successful retry, advance
                execute_next_step(frm, chatContainer);
            } else {
                 append_message(chatContainer, 'System', `Error retrying step ${step_index + 1}: ${r.message.error || 'Unknown error'}`, new Date().toISOString());
                 // Could offer retry again or give up
            }
        },
        error: function(r_err) {
            append_message(chatContainer, 'System', `API Error retrying step ${step_index + 1}.`, new Date().toISOString());
            console.error(r_err);
        }
    });
}


function append_message(chatContainer, sender, text, timestamp) {
    const formattedTimestamp = timestamp ? new Date(timestamp).toLocaleTimeString() : '';
    const messageElement = $(`
        <div class="chat-message" style="margin-bottom: 10px; padding: 8px; border-radius: 5px; background-color: ${sender === 'User' ? '#e1f5fe' : '#f1f1f1'};">
            <strong>${sender}</strong> <span style="font-size: 0.8em; color: #757575;">(${formattedTimestamp})</span>
            <div>${frappe.utils.escape_html(text)}</div>
        </div>
    `);

    // Append the message element to the chat container
    chatContainer.append(messageElement);

    // Check if the message has a linked Chain of Action
    // We need to access the message document itself to get the chain_of_action field.
    // This requires iterating through frm.doc.messages to find the matching message.
    const frm = frappe.ui.form.get_open_form();
    if (frm && frm.doc && frm.doc.messages) {
        const messageDoc = frm.doc.messages.find(msg =>
            msg.sender === sender &&
            msg.message === text &&
            (timestamp ? new Date(msg.timestamp).getTime() === new Date(timestamp).getTime() : true)
        );

        if (messageDoc && messageDoc.chain_of_action) {
            render_chain_of_action(frm, messageDoc.chain_of_action);
        }
    }

    chatContainer.scrollTop(chatContainer[0].scrollHeight); // Scroll to bottom
}

// Function to render the Chain of Action
function render_chain_of_action(frm, chain_of_action_doc_name) {
    const coaContainer = $('#chain-of-action-container');
    coaContainer.empty(); // Clear previous Chain of Action display

    // Store the COA doc name in the container for easy access later
    coaContainer.data('chain-of-action-name', chain_of_action_doc_name);

    coaContainer.html(`<div class="text-muted"><i class="fa fa-spinner fa-spin"></i> ${__('Loading Chain of Action:')} <strong>${chain_of_action_doc_name}</strong></div>`);

    frappe.call({
        method: 'frappe.client.get', // Use standard Frappe client method to get a document
        args: {
            doctype: 'Chain of Action',
            name: chain_of_action_doc_name
        },
        callback: function(r) {
            if (r.message) {
                const coaDoc = r.message;
                let html = `<h4>${__('Chain of Action')} <span class="badge badge-${get_status_color(coaDoc.status)}">${coaDoc.status}</span></h4>`;
                if (coaDoc.description) {
                    html += `<p>${frappe.utils.escape_html(coaDoc.description)}</p>`;
                }
                html += `<h5>${__('Steps')}:</h5>`;
                html += '<ul class="list-group">';

                coaDoc.actions.forEach(action => {
                    html += `<li class="list-group-item d-flex justify-content-between align-items-center">
                                <div>
                                    <strong>Step ${action.step_number}:</strong> ${action.action_type}
                                    <span class="badge badge-${get_status_color(action.status)}">${action.status}</span>
                                    ${action.result ? `<div class="text-muted small">${frappe.utils.escape_html(action.result)}</div>` : ''}
                                </div>
                                <div>
                                    ${render_action_buttons(frm, coaDoc.name, action)}
                                </div>
                            </li>`;
                });

                html += '</ul>';
                coaContainer.html(html);
                attach_action_button_listeners(frm, coaDoc.name);

            } else if (r.exc) {
                coaContainer.html(`<div class="text-danger">${__('Error loading Chain of Action:')} ${chain_of_action_doc_name}</div>`);
                console.error("Error loading Chain of Action:", r.exc);
            } else {
                coaContainer.html(`<div class="text-warning">${__('Chain of Action not found:')} ${chain_of_action_doc_name}</div>`);
            }
        },
        error: function(err) {
            coaContainer.html(`<div class="text-danger">${__('API Error loading Chain of Action.')}</div>`);
            console.error("AJAX Error loading Chain of Action:", err);
        }
    });
}

// Helper function to get status color class
function get_status_color(status) {
    switch (status) {
        case 'Completed': return 'success';
        case 'Failed': return 'danger';
        case 'Executing': return 'warning';
        case 'Pending': return 'secondary';
        default: return 'secondary';
    }
}

// Helper function to render action buttons based on status and type
function render_action_buttons(frm, chain_of_action_doc_name, action) {
    let buttonsHtml = '';
    if (action.status === 'Pending') {
        if (action.action_type === 'clarification') {
            // No button needed, user types response in chat input
        } else {
            buttonsHtml += `<button class="btn btn-primary btn-xs execute-action-btn" data-step-number="${action.step_number}">${__('Execute')}</button>`;
        }
    } else if (action.status === 'Failed') {
         // Check if it's an agent plan/qa step for retry
         let action_details = {};
         try { action_details = JSON.parse(action.details); } catch(e) { console.error("Failed to parse action details for retry check:", action.details, e); }

         if (action_details.type === 'agent' && (action_details.input?.mode === 'plan' || action_details.input?.mode === 'qa')) {
            buttonsHtml += `<button class="btn btn-warning btn-xs retry-action-btn" data-step-number="${action.step_number}">${__('Retry')}</button>`;
         }
    }
    // Add a button to view details (optional, but helpful)
    buttonsHtml += `<button class="btn btn-secondary btn-xs view-details-btn" data-step-number="${action.step_number}">${__('Details')}</button>`;
    return buttonsHtml;
}

// Function to attach event listeners to action buttons
function attach_action_button_listeners(frm, chain_of_action_doc_name) {
    const coaContainer = $('#chain-of-action-container');

    // Remove previous listeners to prevent duplicates
    coaContainer.off('click', '.execute-action-btn');
    coaContainer.off('click', '.retry-action-btn');
    coaContainer.off('click', '.view-details-btn');


    coaContainer.on('click', '.execute-action-btn', function() {
        const stepNumber = $(this).data('step-number');
        execute_chain_step(frm, chain_of_action_doc_name, stepNumber);
    });

    coaContainer.on('click', '.retry-action-btn', function() {
        const stepNumber = $(this).data('step-number');
        // For retry, we might need to prompt for additional context
        frappe.prompt(
            [{fieldname: 'previous_error_context', fieldtype: 'Small Text', label: 'Additional Context (Optional)'}],
            function(values) {
                execute_chain_step(frm, chain_of_action_doc_name, stepNumber, null, values.previous_error_context); // Pass context
            },
            `Retry Step ${stepNumber}`,
            'Retry'
        );
    });

    coaContainer.on('click', '.view-details-btn', function() {
        const stepNumber = $(this).data('step-number');
        // Find the action details from the loaded COA document
        // We need to re-fetch the COA document to ensure we have the latest details
        frappe.call({
            method: 'frappe.client.get',
            args: {
                doctype: 'Chain of Action',
                name: chain_of_action_doc_name
            },
            callback: function(r) {
                if (r.message && r.message.actions) {
                    const coaDoc = r.message;
                    const action = coaDoc.actions.find(a => a.step_number === stepNumber);
                    if (action) {
                        let detailsHtml = `<p><strong>Step ${action.step_number}:</strong> ${action.action_type}</p>`;
                        detailsHtml += `<p><strong>Status:</strong> ${action.status}</p>`;
                        detailsHtml += `<p><strong>Details:</strong></p><pre>${frappe.utils.escape_html(JSON.stringify(JSON.parse(action.details || '{}'), null, 2))}</pre>`;
                        if (action.result) {
                            detailsHtml += `<p><strong>Result:</strong></p><pre>${frappe.utils.escape_html(action.result)}</pre>`;
                        }
                        if (action.user_response) {
                             detailsHtml += `<p><strong>User Response:</strong> ${frappe.utils.escape_html(action.user_response)}</p>`;
                        }

                        frappe.msgprint({
                            title: __('Action Details'),
                            message: detailsHtml,
                            indicator: get_status_color(action.status),
                            wide: true
                        });
                    } else {
                        frappe.msgprint(__('Action details not found.'));
                    }
                } else {
                     frappe.msgprint(__('Could not fetch Chain of Action details.'));
                }
            },
            error: function(err) {
                 frappe.msgprint(__('API Error fetching Chain of Action details.'));
                 console.error("AJAX Error fetching COA details for view:", err);
            }
        });
    });
}

// Function to execute a specific step in the chain
function execute_chain_step(frm, chain_of_action_doc_name, step_number, user_response = null, previous_error_context = null) {
    const chatContainer = $('#chat-container');
    append_message(chatContainer, 'System', `Executing step ${step_number} of Chain of Action ${chain_of_action_doc_name}...`, new Date().toISOString());

    frappe.call({
        method: 'hrms_ai_agents.hrms_ai_agents.api.execute_step_in_chain',
        args: {
            chain_of_action_doc_name: chain_of_action_doc_name,
            step_number_to_execute: step_number,
            user_response: user_response,
            previous_error_context: previous_error_context
        },
        callback: function(r) {
            if (r.message && r.message.status === 'success') {
                append_message(chatContainer, 'System', `Step ${step_number} executed successfully.`, new Date().toISOString());
                // Refresh the Chain of Action display after execution
                render_chain_of_action(frm, chain_of_action_doc_name);
            } else {
                const error_message = r.message ? r.message.error : 'Unknown error.';
                append_message(chatContainer, 'System', `Error executing step ${step_number}: ${error_message}`, new Date().toISOString());
                // Refresh the Chain of Action display to show updated status/error
                render_chain_of_action(frm, chain_of_action_doc_name);
            }
        },
        error: function(r_err) {
            append_message(chatContainer, 'System', `API Error executing step ${step_number}.`, new Date().toISOString());
            console.error("API Error execute_step_in_chain:", r_err);
            // Attempt to refresh the Chain of Action display even on API error
            render_chain_of_action(frm, chain_of_action_doc_name);
        }
    });
}

// Function for standard message sending (requesting a new plan)
function send_standard_message(frm, chatContainer, messageText) {
     // Clear any previously displayed Chain of Action
     $('#chain-of-action-container').empty().removeData('chain-of-action-name');

     frappe.call({
         method: 'hrms_ai_agents.hrms_ai_agents.api.request_chain_of_action_plan',
         args: {
             message: messageText,
             session_id: frm.doc.session_id,
             new_conversation: frm.doc.__islocal
         },
         callback: function(r) {
             if (r.message) {
                 console.log("Chain of Action Plan Response:", r.message);
                 // The API now links the COA to the message, so append_message will handle rendering
                 // We don't need handle_chain_of_action_response here anymore as the COA is linked to the message.
                 // The API response for request_chain_of_action_plan should ideally return the created message doc name
                 // or the full message object including the chain_of_action link.
                 // For now, assuming the message is appended to frm.doc.messages by the API call side effect
                 // and append_message will find it. If not, we might need to fetch the latest messages.

                 // A better approach would be for the API to return the created message object,
                 // and then call append_message with that object.
                 // For now, let's rely on the refresh or a separate fetch if needed.

                 // If the API response includes the new message object:
                 // if (r.message.new_message) {
                 //     append_message(chatContainer, r.message.new_message.sender, r.message.new_message.message, r.message.new_message.timestamp, r.message.new_message.chain_of_action);
                 // } else {
                     // Fallback: Re-render all messages to include the new one and its linked COA
                     // This is less efficient but ensures consistency.
                     reload_and_render_messages(frm, chatContainer);
                 // }

             } else {
                 append_message(chatContainer, 'System', 'Error: Could not get a response.', new Date().toISOString());
                 frappe.msgprint(__('Error processing your request. Please try again.'));
             }
         },
         error: function(r_err) {
             append_message(chatContainer, 'System', 'Error: API call failed.', new Date().toISOString());
             frappe.msgprint(__('API call failed. Check console for details.'));
             console.error("API Error request_chain_of_action_plan:", r_err);
         }
     });
 }

 // Function to reload the conversation document and re-render messages
 function reload_and_render_messages(frm, chatContainer) {
     frm.reload_doc().then(() => {
         chatContainer.empty(); // Clear existing messages
         $('#chain-of-action-container').empty().removeData('chain-of-action-name'); // Clear COA display
         if (frm.doc.messages && frm.doc.messages.length > 0) {
             frm.doc.messages.forEach(msg => {
                 // Pass chain_of_action to append_message
                 append_message(chatContainer, msg.sender, msg.message, msg.timestamp, msg.chain_of_action);
             });
         }
     });
 }

 // Initial load of messages and COA on refresh
 frappe.ui.form.on('Conversation', 'refresh', function(frm) {
     if (frm.doc.chat_html) {
         frm.fields_dict['chat_html'].$wrapper.empty();
         // Use the custom_chat_html_content defined earlier in the script
         frm.fields_dict['chat_html'].$wrapper.html(custom_chat_html_content);

         const chatContainer = $('#chat-container');
         chatContainer.empty(); // Clear existing messages on refresh
         $('#chain-of-action-container').empty().removeData('chain-of-action-name'); // Clear COA display on refresh

         if (frm.doc.messages && frm.doc.messages.length > 0) {
             frm.doc.messages.forEach(msg => {
                 // Pass chain_of_action to append_message
                 append_message(chatContainer, msg.sender, msg.message, msg.timestamp, msg.chain_of_action);
             });
         }

         // Re-attach event listeners after rendering
         render_chat_interface(frm); // This function now primarily attaches listeners
     }
 });

 // Redefine render_chat_interface to only attach listeners
 function render_chat_interface(frm) {
     const chatInput = $('#chat-input');
     const sendButton = $('#send-button');
     const fileUpload = $('#file-upload');
     const uploadButton = $('#upload-button');
     const coaContainer = $('#chain-of-action-container');

     // Remove previous listeners to prevent duplicates
     sendButton.off('click');
     uploadButton.off('click');
     // Delegated event listeners are attached to coaContainer, so remove them there
     coaContainer.off('click', '.execute-action-btn');
     coaContainer.off('click', '.retry-action-btn');
     coaContainer.off('click', '.view-details-btn');


     // Attach send button listener (handles clarification and standard messages)
     sendButton.on('click', function() {
         const messageText = chatInput.val();
         if (messageText.trim() === '') {
             return;
         }

         const currentCoaDocName = coaContainer.data('chain-of-action-name');

         if (currentCoaDocName) {
             // Fetch the latest COA document to check its status and steps
             frappe.call({
                 method: 'frappe.client.get',
                 args: {
                     doctype: 'Chain of Action',
                     name: currentCoaDocName
                 },
                 callback: function(r) {
                     if (r.message && r.message.actions) {
                         const coaDoc = r.message;
                         const pendingClarificationStep = coaDoc.actions.find(action =>
                             action.status === 'Pending' &&
                             action.action_type === 'clarification'
                         );

                         if (pendingClarificationStep) {
                             // Append user message first
                             append_message(chatContainer, 'User', messageText, new Date().toISOString());
                             chatInput.val('');

                             // Execute the clarification step with user response
                             execute_chain_step(frm, currentCoaDocName, pendingClarificationStep.step_number, messageText);

                         } else {
                             // No pending clarification, proceed with standard message sending
                             append_message(chatContainer, 'User', messageText, new Date().toISOString());
                             chatInput.val('');
                             send_standard_message(frm, chatContainer, messageText);
                         }
                     } else {
                         // Error fetching COA or no actions, proceed with standard message
                         console.error("Could not fetch COA or actions to check for clarification.");
                         append_message(chatContainer, 'User', messageText, new Date().toISOString());
                         chatInput.val('');
                         send_standard_message(frm, chatContainer, messageText);
                     }
                 },
                 error: function(err) {
                     console.error("API Error fetching COA to check for clarification:", err);
                     // API error, proceed with standard message
                     append_message(chatContainer, 'User', messageText, new Date().toISOString());
                     chatInput.val('');
                     send_standard_message(frm, chatContainer, messageText);
                 }
             });
         } else {
             // No Chain of Action currently displayed, proceed with standard message sending
             append_message(chatContainer, 'User', messageText, new Date().toISOString());
             chatInput.val('');
             send_standard_message(frm, chatContainer, messageText);
         }
     });

     // Attach file upload listener
     uploadButton.on('click', function() {
         const file = fileUpload[0].files[0];
         if (!file) {
             frappe.msgprint(__('Please select a file to upload.'));
             return;
         }

         const reader = new FileReader();
         reader.onload = function(e) {
             const file_content = e.target.result.split(',')[1]; // Base64 content
             frappe.call({
                 method: 'hrms_ai_agents.hrms_ai_agents.api.handle_file_upload',
                 args: {
                     file_name: file.name,
                     file_content: file_content,
                     session_id: frm.doc.session_id,
                 },
                 callback: function(r) {
                     if (r.message && r.message.status === 'success') {
                         append_message(chatContainer, 'System', `File "${file.name}" uploaded successfully. ${r.message.info || ''}`, new Date().toISOString());
                         frappe.show_alert({ message: __('File uploaded successfully.'), indicator: 'green' });
                     } else {
                         append_message(chatContainer, 'System', `Error uploading file "${file.name}". ${r.message.error || ''}`, new Date().toISOString());
                         frappe.msgprint(__('Error uploading file. ') + (r.message.error || 'Unknown error.'));
                     }
                 },
                 error: function(r) {
                     append_message(chatContainer, 'System', `Error uploading file "${file.name}". API call failed.`, new Date().toISOString());
                     frappe.msgprint(__('File upload API call failed.'));
                     console.error("API Error handle_file_upload:", r);
                 }
             });
         };
         reader.readAsDataURL(file);
         fileUpload.val(''); // Clear the file input
     });

     // Attach listeners for Chain of Action buttons (delegated)
     // The COA name is stored in the container data when rendered
     const currentCoaDocNameOnLoad = coaContainer.data('chain-of-action-name');
     if (currentCoaDocNameOnLoad) {
         attach_action_button_listeners(frm, currentCoaDocNameOnLoad);
     }
 }

 // Initial render on form load
 $(document).ready(function() {
     const frm = frappe.ui.form.get_open_form();
     if (frm && frm.doctype === 'Conversation') {
         // The refresh handler already sets up the initial view
         // render_chat_interface(frm); // This is now called by the refresh handler
     }
 });