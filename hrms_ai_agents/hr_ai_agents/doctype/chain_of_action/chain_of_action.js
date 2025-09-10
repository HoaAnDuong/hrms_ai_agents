// Copyright (c) 2025, Hoa An Duong and contributors
// For license information, please see license.txt

frappe.ui.form.on("Chain of Action", {
	refresh(frm) {
		// Add a button to execute the chain
		frm.add_custom_button(__('Execute Chain'), async function() {
			// frm.clear_custom_timers(); // Clear any previous timers - Removed this line
			await executeChain(frm);
		});

		// Add a button to load actions from a template
		frm.add_custom_button(__('Load Template'), function() {
			frappe.prompt([
				{
					label: __('Select Chain of Action Template'),
					fieldname: 'template',
					fieldtype: 'Link',
					options: 'Chain of Action Template',
					reqd: 1
				}
			], function(values) {
				if (values.template) {
					// Call the server-side method to load actions from the template
					frm.call({
						method: 'load_actions_from_template',
						doc: frm.doc,
						args: {
							template: values.template
						},
						callback: function(r) {
							if (r.message) {
								frappe.msgprint(r.message);
								frm.refresh_fields('actions'); // Refresh the actions child table
							}
						}
					});
				}
			}, __('Load Template'), __('Load'));
		});
	},
});

async function executeChain(frm) {
	let status = '';
	let allow_execute = null;
	let rollback = null;

	// Get the total number of steps
	const total_steps = frm.doc.actions ? frm.doc.actions.length : 0;

    // --- Initial Prompt Here ---
	// if (!(current_action && current_action.pause_for_user_consideration && current_action.status == "Executing")){
    await new Promise((resolve) => {
        frappe.prompt([
            {
                label: __('Enter Message'),
                fieldname: 'user_message',
                fieldtype: 'Text',
                reqd: 1,
                default: frm.doc.current_message || '' // Set default to current message
            },
            {
                label: __('Attach File (Optional)'),
                fieldname: 'attached_file',
                fieldtype: 'Attach',
                default: frm.doc.current_file_relative_url || '' // Set default to current file URL
            }
        ], function(values) {
            // Set the initial message and file URL directly on the document
            frm.set_value('current_message', values.user_message);
            frm.set_value('current_file_relative_url', values.attached_file || null);
            resolve();
        }, __('Initial Message and File'), __('Submit'));
    });
	

    // If user cancelled the initial prompt or didn't provide message, stop execution
    if (!frm.doc.current_message || !frm.doc.current_message.trim()) {
        frappe.msgprint(__('Execution cancelled: Message not provided.'), 'warning');
        frm.enable_save();
        frm.refresh_fields();
        return; // Exit the function
    }
    // --- End Initial Prompt ---


	// Loop while the current step is within the bounds of the actions and status is not failed or completed
	while (frm.doc.current_step && frm.doc.current_step <= total_steps) {
		frm.disable_save(); // Disable save while executing
		frm.refresh_fields(); // Refresh fields to show current status


		frappe.msgprint(__('Executing step {0}...', [frm.doc.current_step]), 'info');

		// Get the current action
		const current_action = frm.doc.actions[frm.doc.current_step - 1];

		// Check if the current action requires user consideration before execution
		if (current_action && current_action.pause_for_user_consideration && current_action.status == "Executing") {
			frappe.msgprint(__('Step {0} requires user consideration before execution.', [frm.doc.current_step]), 'info');
			console.log("Step requires user consideration before execution. Action:", current_action);

			let message_content = `Step ${frm.doc.current_step} requires your input.<br>Action Details: ${JSON.stringify(current_action, null, 2)}`;

			// Assuming result from previous step or action details are available on current_action
			if (current_action.result && typeof current_action.result === 'object' && current_action.result.answer) {
				message_content = `Step ${frm.doc.current_step} requires your input.<br>Answer: ${current_action.result.answer}<br>Action Details: ${JSON.stringify(current_action, null, 2)}`;
			} else if (current_action.result) {
				message_content = `Step ${frm.doc.current_step} requires your input.<br>Result: ${JSON.stringify(current_action.result, null, 2)}`;
			}


			frappe.msgprint({
				title: __('User Consideration Required'),
				message: message_content,
				indicator: 'blue'
			});

			// Use frappe.ui.Dialog for the pause prompt with custom buttons
			await new Promise((resolve) => {
				let pause_dialog = new frappe.ui.Dialog({
					title: __('User Input for Step {0}', [frm.doc.current_step]),
					fields: [
						{
							label: __('New User Message (Optional)'),
							fieldname: 'new_user_message',
							fieldtype: 'Text',
							default: frm.doc.current_message || '' // Keep previous user message as default
						},
						{ // Add new field for file attachment in pause prompt
							label: __('Attach New File (Optional)'),
							fieldname: 'new_attached_file',
							fieldtype: 'Attach',
							default: frm.doc.current_file_relative_url || '' // Keep previous file as default
						},
						{ // Add End Step button as a field
							label: __('End Step'),
							fieldname: 'end_step_button',
							fieldtype: 'Button',
							click: function() {
								// Get current values from dialog fields
								const values = pause_dialog.get_values();
								// Update the document fields based on user input in the pause prompt
								frm.set_value('current_message', values.new_user_message || null);
								const new_file_url = values.new_attached_file || null;
								if (new_file_url !== null) {
									frm.set_value('current_file_relative_url', new_file_url);
								} else if (values.new_attached_file === '') { // Handle clearing the attachment
									frm.set_value('current_file_relative_url', null);
								}
								allow_execute = 0; // End Step
								rollback = 0; // End Step
								pause_dialog.hide();
								resolve();
							}
						}
					],
					size: 'small',
					primary_action_label: __('Proceed and Continue'),
					primary_action: function(values) {
						// Update the document fields based on user input in the pause prompt
						frm.set_value('current_message', values.new_user_message || null);
						const new_file_url = values.new_attached_file || null;
						if (new_file_url !== null) {
							 frm.set_value('current_file_relative_url', new_file_url);
						} else if (values.new_attached_file === '') { // Handle clearing the attachment
							 frm.set_value('current_file_relative_url', null);
						}
						allow_execute = 1; // Proceed and Continue
						rollback = 1; // Proceed and Continue
						pause_dialog.hide();
						resolve();
					},
					secondary_action_label: __('Reject and Continue'),
					secondary_action: function(values) {
						// // Update the document fields based on user input in the pause prompt
						// frm.set_value('current_message', values.new_user_message || null);
						// const new_file_url = values.new_attached_file || null;
						// if (new_file_url !== null) {
						// 	 frm.set_value('current_file_relative_url', new_file_url);
						// } else if (values.new_attached_file === '') { // Handle clearing the attachment
						// 	 frm.set_value('current_file_relative_url', null);
						// }
						allow_execute = 0; // Reject and Continue
						rollback = 1; // Reject and Continue
						pause_dialog.hide();
						resolve();
					}
					// Removed custom_actions as End Step is now a field
				});
				pause_dialog.show();
			});

		} else {
			// If not paused for consideration, clear user input flags for automatic execution
			allow_execute = null;
			rollback = null;
            // For automatic steps, use the existing current_message and current_file_relative_url
		}

		try {
			const response = await frm.call({
				doc: frm.doc, // Call the method on the current document
				method: 'execute_step', // Method name
				args: {
					user_message: frm.doc.current_message, // Use the document field
                    file_relative_url: frm.doc.current_file_relative_url, // Use the document field
					allow_execute: allow_execute,
					rollback: rollback
				},
				freeze: true, // Freeze the UI
				freeze_message: __('Executing Step {0}...', [frm.doc.current_step])
			});

			status = response.message.status;
			const result = response.message.result;
			const step = response.message.step;
			const generated_chain_of_action = response.message.generated_chain_of_action;

			// frm.set_value('current_step', step); // Server-side now updates current_step

			if (status === 'rolled_back') {
				frappe.msgprint(__('Rolled back to step {0}.', [response.message.next_step]), 'info');
				// Server-side already updated self.current_step
				// Clear flags for the next potential pause prompt
				allow_execute = null;
				rollback = null;
			} else if (status === 'completed') {
				frappe.msgprint(__('Chain of Action completed.'), 'success');
				// Loop will terminate
			} else if (status === 'failed') {
				frappe.msgprint(__('Chain of Action failed at step {0}.', [step]), 'danger');
				// Loop will terminate
			} else if (status === 'not_started') {
				frappe.msgprint(__('Chain of Action not started.'), 'warning');
				// Loop will terminate
			} else {
				// For other statuses (like 'Executing' for non-paused steps),
				// the server-side increments current_step.
				// Clear flags for the next potential pause prompt
				allow_execute = null;
				rollback = null;
			}

		} catch (error) {
			status = 'failed';
			frappe.msgprint(__('An error occurred during execution: {0}', [error.message]), 'danger');
			console.error("Execution Error:", error);
			break;
		}
	}
	frm.enable_save(); // Re-enable save after execution stops
	frm.refresh_fields();
}
