<template>
  <div class="main-container gjs-grid-row">
    <!-- Left Column (Chat History) -->
    <ChatHistorySection />

    <!-- Middle Column (Workspace) -->
    <div class="middle-column gjs-grid-column">
      <MobileHeader/>
      <div class="middle-content"> <!-- Scroll wrapper -->
        <h1>HR Management</h1>
        <h2 id="irjfpq">Employee Profile (Add/Edit)</h2>
        <!-- Employee Form -->
        <div class="employee-form">
          <!-- CV Upload Section -->
          <!-- <div id="ifk5bh" class="form-section cv-upload-section gjs-grid-row">
            <h4><i class="fa-solid fa-file-upload"></i> Import from CV (UC-01, FR-18)</h4>
            <div class="form-group gjs-grid-column">
              <label for="cv-file">Upload CV (.pdf, .docx)</label>
              <input type="file" id="cv-file" name="cv-file"/>
            </div>
            <div class="status gjs-grid-column">
              <i class="fa-solid fa-info-circle"></i> Status: Ready / Processing... / Extracted.
            </div>
            <div class="extracted-data gjs-grid-column">
              <strong>Extracted Data (Placeholder):</strong><br/>
              - Full Name: Nguyễn Văn A<br/>
              - Email: a@example.com<br/>
              - Phone: 090xxxxxxx<br/>
              - Experience: 3 years at XYZ Corp (Developer)...<br/><em>(Comparison view shown here if updating - UC-01 2.A1.3)</em>
            </div>
            <div class="cv-actions gjs-grid-column">
              <button type="button" class="primary"><i class="fa-solid fa-check"></i> Apply CV Data</button>
              <button type="button" class="secondary"><i class="fa-solid fa-times"></i> Cancel CV</button>
            </div>
          </div> -->
          <!-- Basic Information -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-user"></i> Basic Information</h3>
            <template v-if="isFetchingEmployee">
              <p style="text-align: center;">Loading Employee Details...</p>
            </template>
            <template v-else-if="employeeError">
              <p style="text-align: center; color: red;">Error loading employee: {{ employeeError.message }}</p>
            </template>
            <template v-else-if="employeeDetails">
              <div class="form-grid gjs-grid-row">
                <div class="form-group gjs-grid-column">
                  <label for="naming_series">Series</label>
                  <input type="text" id="naming_series" name="naming_series" v-model="employeeDetails.naming_series" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="employee_number">Employee Number</label>
                  <input type="text" id="employee_number" name="employee_number" v-model="employeeDetails.name" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="first_name">First Name</label>
                  <input type="text" id="first_name" name="first_name" v-model="employeeDetails.first_name" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="middle_name">Middle Name</label>
                  <input type="text" id="middle_name" name="middle_name" v-model="employeeDetails.middle_name" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="last_name">Last Name</label>
                  <input type="text" id="last_name" name="last_name" v-model="employeeDetails.last_name" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="employee_name">Full Name (Readonly)</label>
                  <input type="text" id="employee_name" name="employee_name" v-model="employeeDetails.employee_name" readonly=""/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="date_of_birth">Date of Birth</label>
                  <input type="date" id="date_of_birth" name="date_of_birth" v-model="employeeDetails.date_of_birth" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="gender">Gender</label>
                  <select id="gender" name="gender" v-model="employeeDetails.gender" class="shadow-border">
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="salutation">Salutation</label>
                  <input type="text" id="salutation" name="salutation" v-model="employeeDetails.salutation" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="avatar">Image</label>
                  <input type="file" id="avatar" name="avatar"/>
                  <div class="image-placeholder"><i class="fa-solid fa-image"></i> Avatar</div>
                  <!-- Display image if available -->
                  <img v-if="employeeDetails.image" :src="employeeDetails.image" alt="Employee Image" class="employee-image"/>
                </div>
              </div>
            </template>
          </div>
          <!-- User Details -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-user-cog"></i> User Details</h3>
            <template v-if="isFetchingEmployee">
              <p style="text-align: center;">Loading User Details...</p>
            </template>
            <template v-else-if="employeeError">
              <p style="text-align: center; color: red;">Error loading user details: {{ employeeError.message }}</p>
            </template>
            <template v-else-if="employeeDetails">
              <div class="form-grid gjs-grid-row">
                <div class="form-group gjs-grid-column">
                  <label for="user_id">User ID (ERPNext User)</label>
                  <input type="text" id="user_id" name="user_id" v-model="employeeDetails.user_id" readonly=""/>
                </div>
                <div class="form-group gjs-grid-column">
                  <button type="button" class="secondary"><i class="fa-solid fa-user-plus"></i> Create User</button>
                </div>
                <div class="form-group gjs-grid-column">
                  <input type="checkbox" id="create_user_permission" name="create_user_permission" v-model="employeeDetails.create_user_permission"/>
                  <label for="create_user_permission">Create User Permission</label>
                </div>
              </div>
            </template>
          </div>
          <!-- Contact Information -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-address-book"></i> Contact Information</h3>
             <template v-if="isFetchingEmployee">
              <p style="text-align: center;">Loading Contact Information...</p>
            </template>
             <template v-else-if="employeeError">
              <p style="text-align: center; color: red;">Error loading contact information: {{ employeeError.message }}</p>
            </template>
            <template v-else-if="employeeDetails">
              <div class="form-grid gjs-grid-row">
                <div class="form-group gjs-grid-column">
                  <label for="cell_number">Mobile Number</label>
                  <input type="tel" id="cell_number" name="cell_number" v-model="employeeDetails.cell_number" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="personal_email">Personal Email</label>
                  <input type="email" id="personal_email" name="personal_email" v-model="employeeDetails.personal_email" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="company_email">Company Email</label>
                  <input type="email" id="company_email" name="company_email" v-model="employeeDetails.company_email" class="shadow-border"/>
                </div>
                <div id="i35kh6" class="form-group gjs-grid-column"> <!-- Span across columns -->
                  <label for="current_address">Current Address</label>
                  <textarea id="current_address" name="current_address" v-model="employeeDetails.current_address" class="shadow-border"></textarea>
                </div>
                <div id="i0p5l9" class="form-group gjs-grid-column">
                  <label for="permanent_address">Permanent Address</label>
                  <textarea id="permanent_address" name="permanent_address" v-model="employeeDetails.permanent_address" class="shadow-border"></textarea>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="prefered_contact_email">Preferred Contact Email</label>
                  <select id="prefered_contact_email" name="prefered_contact_email" v-model="employeeDetails.prefered_contact_email" class="shadow-border">
                    <option value="Company Email">Company Email</option>
                    <option value="Personal Email">Personal Email</option>
                    <option value="User ID">User ID</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="prefered_email">Preferred Email</label>
                  <input type="email" id="prefered_email" name="prefered_email" v-model="employeeDetails.prefered_email" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <input type="checkbox" id="unsubscribed" name="unsubscribed" v-model="employeeDetails.unsubscribed"/>
                  <label for="unsubscribed">Unsubscribed</label>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="current_accommodation_type">Current Address Is</label>
                  <select id="current_accommodation_type" name="current_accommodation_type" v-model="employeeDetails.current_accommodation_type" class="shadow-border">
                    <option value="Rented">Rented</option>
                    <option value="Owned">Owned</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="permanent_accommodation_type">Permanent Address Is</label>
                  <select id="permanent_accommodation_type" name="permanent_accommodation_type" v-model="employeeDetails.permanent_accommodation_type" class="shadow-border">
                    <option value="Rented">Rented</option>
                    <option value="Owned">Owned</option>
                  </select>
                </div>
              </div>
            </template>
          </div>
          <!-- Emergency Contact Details -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-phone-alt"></i> Emergency Contact Details</h3>
            <template v-if="isFetchingEmployee">
              <p style="text-align: center;">Loading Emergency Contact Details...</p>
            </template>
            <template v-else-if="employeeError">
              <p style="text-align: center; color: red;">Error loading emergency contact details: {{ employeeError.message }}</p>
            </template>
            <template v-else-if="employeeDetails">
              <div class="form-grid gjs-grid-row">
                <div class="form-group gjs-grid-column">
                  <label for="person_to_be_contacted">Emergency Contact Name</label>
                  <input type="text" id="person_to_be_contacted" name="person_to_be_contacted" v-model="employeeDetails.person_to_be_contacted" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="emergency_phone_number">Emergency Phone</label>
                  <input type="tel" id="emergency_phone_number" name="emergency_phone_number" v-model="employeeDetails.emergency_phone_number" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="relation">Relation</label>
                  <input type="text" id="relation" name="relation" v-model="employeeDetails.relation" class="shadow-border"/>
                </div>
              </div>
            </template>
          </div>
          <!-- Job Information -->
          <div class="form-section shadow-border">
            <h3><i class="fa-solid fa-briefcase"></i> Job Information</h3>
             <template v-if="isFetchingEmployee || isFetchingDepartmentList || isFetchingDesignationList || isFetchingAllEmployeeList || isFetchingEmploymentTypeList || isFetchingBranchList || isFetchingGradeList">
              <p style="text-align: center;">Loading Job Information...</p>
            </template>
             <template v-else-if="employeeError || departmentListError || designationListError || allEmployeeListError || employmentTypeListError || branchListError || gradeListError">
              <p style="text-align: center; color: red;">Error loading job information: {{ employeeError?.message || departmentListError?.message || designationListError?.message || allEmployeeListError?.message || employmentTypeListError?.message || branchListError?.message || gradeListError?.message }}</p>
            </template>
            <template v-else-if="employeeDetails">
              <div class="form-grid gjs-grid-row">
                <div class="form-group gjs-grid-column">
                  <label for="company">Company</label>
                  <select id="company" name="company" v-model="employeeDetails.company" class="shadow-border">
                    <option value="Main Company">Main Company</option>
                    <!-- Populate with companies if needed -->
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="designation">Designation</label>
                  <router-link v-if="employeeDetails && employeeDetails.designation" :to="{ name: 'position-details', params: { name: employeeDetails.designation } }">{{ employeeDetails.designation }}</router-link>
                  <select id="designation" name="designation" v-model="employeeDetails.designation" class="shadow-border">
                    <option v-for="designation in designations" :key="designation.name" :value="designation.name">{{ designation.name }}</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="department">Department</label>
                  <router-link v-if="employeeDetails && employeeDetails.department" :to="{ name: 'department-details', params: { name: employeeDetails.department } }">{{ employeeDetails.department }}</router-link>
                  <select id="department" name="department" v-model="employeeDetails.department" class="shadow-border">
                    <option v-for="department in departments" :key="department.name" :value="department.name">{{ department.name }}</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="employment_type">Employment Type</label>
                  <select id="employment_type" name="employment_type" v-model="employeeDetails.employment_type" class="shadow-border">
                    <option v-for="type in employmentTypes" :key="type.name" :value="type.name">{{ type.name }}</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="branch">Branch</label>
                  <select id="branch" name="branch" v-model="employeeDetails.branch" class="shadow-border">
                    <option v-for="branch in branches" :key="branch.name" :value="branch.name">{{ branch.name }}</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="grade">Grade</label>
                  <select id="grade" name="grade" v-model="employeeDetails.grade" class="shadow-border">
                    <option v-for="grade in grades" :key="grade.name" :value="grade.name">{{ grade.name }}</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="date_of_joining">Date of Joining</label>
                  <input type="date" id="date_of_joining" name="date_of_joining" v-model="employeeDetails.date_of_joining" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="contract_end_date">Contract End Date</label>
                  <input type="date" id="contract_end_date" name="contract_end_date" v-model="employeeDetails.contract_end_date" class="shadow-border"/>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="status">Status</label>
                  <select id="status" name="status" v-model="employeeDetails.status" class="shadow-border">
                    <option value="Active">Active</option>
                    <option value="Inactive">Inactive</option>
                    <option value="Left">Left</option>
                  </select>
                </div>
                <div class="form-group gjs-grid-column">
                  <label for="reports_to">Reports To</label>
                  <select id="reports_to" name="reports_to" v-model="employeeDetails.reports_to" class="shadow-border">
                     <option v-for="employee in allEmployees" :key="employee.name" :value="employee.name">{{ employee.employee_name }}</option>
                   </select>
                 </div>
               </div>
             </template>
           </div>
           <!-- Joining Information -->
           <div class="form-section shadow-border">
             <h3><i class="fa-solid fa-user-plus"></i> Joining Information</h3>
             <template v-if="isFetchingEmployee">
               <p style="text-align: center;">Loading Joining Information...</p>
             </template>
             <template v-else-if="employeeError">
               <p style="text-align: center; color: red;">Error loading joining information: {{ employeeError.message }}</p>
             </template>
             <template v-else-if="employeeDetails">
               <div class="form-grid gjs-grid-row">
                 <div class="form-group gjs-grid-column">
                   <label for="job_applicant">Job Applicant</label>
                   <input type="text" id="job_applicant" name="job_applicant" v-model="employeeDetails.job_applicant" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="scheduled_confirmation_date">Offer Date</label>
                   <input type="date" id="scheduled_confirmation_date" name="scheduled_confirmation_date" v-model="employeeDetails.scheduled_confirmation_date" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="final_confirmation_date">Confirmation Date</label>
                   <input type="date" id="final_confirmation_date" name="final_confirmation_date" v-model="employeeDetails.final_confirmation_date" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="notice_number_of_days">Notice (days)</label>
                   <input type="number" id="notice_number_of_days" name="notice_number_of_days" v-model="employeeDetails.notice_number_of_days" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="date_of_retirement">Date Of Retirement</label>
                   <input type="date" id="date_of_retirement" name="date_of_retirement" v-model="employeeDetails.date_of_retirement" class="shadow-border"/>
                 </div>
               </div>
             </template>
           </div>
           <!-- Attendance & Leaves -->
           <div class="form-section shadow-border">
             <h3><i class="fa-solid fa-calendar-check"></i> Attendance & Leaves</h3>
             <template v-if="isFetchingEmployee || isFetchingHolidayList || isFetchingShiftTypeList || isFetchingUserList">
               <p style="text-align: center;">Loading Attendance & Leaves Information...</p>
             </template>
             <template v-else-if="employeeError || holidayListError || shiftTypeListError || userListError">
               <p style="text-align: center; color: red;">Error loading attendance & leaves information: {{ employeeError?.message || holidayListError?.message || shiftTypeListError?.message || userListError?.message }}</p>
             </template>
             <template v-else-if="employeeDetails">
               <div class="form-grid gjs-grid-row">
                 <div class="form-group gjs-grid-column">
                   <label for="attendance_device_id">Attendance Device ID (Biometric/RF tag ID)</label>
                   <input type="text" id="attendance_device_id" name="attendance_device_id" v-model="employeeDetails.attendance_device_id" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="holiday_list">Holiday List</label>
                   <select id="holiday_list" name="holiday_list" v-model="employeeDetails.holiday_list" class="shadow-border">
                     <option v-for="holiday in holidayLists" :key="holiday.name" :value="holiday.name">{{ holiday.name }}</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="default_shift">Default Shift</label>
                   <select id="default_shift" name="default_shift" v-model="employeeDetails.default_shift" class="shadow-border">
                     <option v-for="shift in shiftTypes" :key="shift.name" :value="shift.name">{{ shift.name }}</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="expense_approver">Expense Approver</label>
                   <select id="expense_approver" name="expense_approver" v-model="employeeDetails.expense_approver" class="shadow-border">
                     <option v-for="user in users" :key="user.name" :value="user.name">{{ user.full_name || user.name }}</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="leave_approver">Leave Approver</label>
                   <select id="leave_approver" name="leave_approver" v-model="employeeDetails.leave_approver" class="shadow-border">
                     <option v-for="user in users" :key="user.name" :value="user.name">{{ user.full_name || user.name }}</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="shift_request_approver">Shift Request Approver</label>
                   <select id="shift_request_approver" name="shift_request_approver" v-model="employeeDetails.shift_request_approver" class="shadow-border">
                     <option v-for="user in users" :key="user.name" :value="user.name">{{ user.full_name || user.name }}</option>
                   </select>
                 </div>
               </div>
             </template>
           </div>
           <!-- Salary Information -->
           <div class="form-section shadow-border">
             <h3><i class="fa-solid fa-dollar-sign"></i> Salary Information</h3>
             <template v-if="isFetchingEmployee || isFetchingCurrencyList || isFetchingCostCenterList">
               <p style="text-align: center;">Loading Salary Information...</p>
             </template>
             <template v-else-if="employeeError || currencyListError || costCenterListError">
               <p style="text-align: center; color: red;">Error loading salary information: {{ employeeError?.message || currencyListError?.message || costCenterListError?.message }}</p>
             </template>
             <template v-else-if="employeeDetails">
               <div class="form-grid gjs-grid-row">
                 <div class="form-group gjs-grid-column">
                   <label for="ctc">Cost to Company (CTC)</label>
                   <input type="number" id="ctc" name="ctc" v-model="employeeDetails.ctc" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="salary_currency">Salary Currency</label>
                   <select id="salary_currency" name="salary_currency" v-model="employeeDetails.salary_currency" class="shadow-border">
                     <option v-for="currency in currencies" :key="currency.name" :value="currency.name">{{ currency.name }}</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="salary_mode">Salary Mode</label>
                   <select id="salary_mode" name="salary_mode" v-model="employeeDetails.salary_mode" class="shadow-border">
                     <option value="Bank">Bank</option>
                     <option value="Cash">Cash</option>
                     <option value="Cheque">Cheque</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="payroll_cost_center">Payroll Cost Center</label>
                   <select id="payroll_cost_center" name="payroll_cost_center" v-model="employeeDetails.payroll_cost_center" class="shadow-border">
                     <option v-for="costCenter in costCenters" :key="costCenter.name" :value="costCenter.name">{{ costCenter.name }}</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="bank_name">Bank Name</label>
                   <input type="text" id="bank_name" name="bank_name" v-model="employeeDetails.bank_name" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="bank_ac_no">Bank A/C No.</label>
                   <input type="text" id="bank_ac_no" name="bank_ac_no" v-model="employeeDetails.bank_ac_no" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="iban">IBAN</label>
                   <input type="text" id="iban" name="iban" v-model="employeeDetails.iban" class="shadow-border"/>
                 </div>
               </div>
             </template>
           </div>
           <!-- Personal Details -->
           <div class="form-section shadow-border">
             <h3><i class="fa-solid fa-id-card"></i> Personal Details</h3>
             <template v-if="isFetchingEmployee || isFetchingHealthInsuranceProviderList">
               <p style="text-align: center;">Loading Personal Details...</p>
             </template>
             <template v-else-if="employeeError || healthInsuranceProviderListError">
               <p style="text-align: center; color: red;">Error loading personal details: {{ employeeError?.message || healthInsuranceProviderListError?.message }}</p>
             </template>
             <template v-else-if="employeeDetails">
               <div class="form-grid gjs-grid-row">
                 <div class="form-group gjs-grid-column">
                   <label for="marital_status">Marital Status</label>
                   <select id="marital_status" name="marital_status" v-model="employeeDetails.marital_status" class="shadow-border">
                     <option value="Single">Single</option>
                     <option value="Married">Married</option>
                     <option value="Divorced">Divorced</option>
                     <option value="Widowed">Widowed</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="family_background">Family Background</label>
                   <textarea id="family_background" name="family_background" v-model="employeeDetails.family_background" class="shadow-border"></textarea>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="blood_group">Blood Group</label>
                   <select id="blood_group" name="blood_group" v-model="employeeDetails.blood_group" class="shadow-border">
                     <option value="A+">A+</option>
                     <option value="A-">A-</option>
                     <option value="B+">B+</option>
                     <option value="B-">B-</option>
                     <option value="AB+">AB+</option>
                     <option value="AB-">AB-</option>
                     <option value="O+">O+</option>
                     <option value="O-">O-</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="health_details">Health Details</label>
                   <textarea id="health_details" name="health_details" v-model="employeeDetails.health_details" class="shadow-border"></textarea>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="health_insurance_provider">Health Insurance Provider</label>
                   <select id="health_insurance_provider" name="health_insurance_provider" v-model="employeeDetails.health_insurance_provider" class="shadow-border">
                     <option v-for="provider in healthInsuranceProviders" :key="provider.name" :value="provider.name">{{ provider.name }}</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="health_insurance_no">Health Insurance No</label>
                   <input type="text" id="health_insurance_no" name="health_insurance_no" v-model="employeeDetails.health_insurance_no" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="passport_number">Passport Number</label>
                   <input type="text" id="passport_number" name="passport_number" v-model="employeeDetails.passport_number" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="valid_upto">Valid Upto</label>
                   <input type="date" id="valid_upto" name="valid_upto" v-model="employeeDetails.valid_upto" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="date_of_issue">Date of Issue</label>
                   <input type="date" id="date_of_issue" name="date_of_issue" v-model="employeeDetails.date_of_issue" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="place_of_issue">Place of Issue</label>
                   <input type="text" id="place_of_issue" name="place_of_issue" v-model="employeeDetails.place_of_issue" class="shadow-border"/>
                 </div>
               </div>
             </template>
           </div>
           <!-- Profile Information -->
           <div class="form-section shadow-border">
             <h3><i class="fa-solid fa-address-card"></i> Profile Information</h3>
             <template v-if="isFetchingEmployee">
               <p style="text-align: center;">Loading Profile Information...</p>
             </template>
             <template v-else-if="employeeError">
               <p style="text-align: center; color: red;">Error loading profile information: {{ employeeError.message }}</p>
             </template>
             <template v-else-if="employeeDetails">
               <div class="form-grid gjs-grid-row">
                 <div class="form-group gjs-grid-column">
                   <label for="bio">Bio / Cover Letter</label>
                   <textarea id="bio" name="bio" v-model="employeeDetails.bio" class="shadow-border"></textarea>
                 </div>
               </div>
               <div class="table-section shadow-border">
                 <h4>Education</h4>
                 <table class="data-table">
                   <thead>
                     <tr>
                       <th>School/University</th>
                       <th>Qualification</th>
                       <th>Level</th>
                       <th>Year of Passing</th>
                       <th>Class / Percentage</th>
                       <th>Major/Optional Subjects</th>
                       <th>Actions</th>
                     </tr>
                   </thead>
                   <tbody>
                     <tr v-if="!employeeDetails.education || employeeDetails.education.length === 0">
                       <td colspan="7" style="text-align: center;">No education records found.</td>
                     </tr>
                     <tr v-for="(edu, index) in employeeDetails.education" :key="edu.name || index">
                       <td><input type="text" v-model="edu.school_univ" class="shadow-border"/></td>
                       <td><input type="text" v-model="edu.qualification" class="shadow-border"/></td>
                       <td>
                         <select v-model="edu.level" class="shadow-border">
                           <option value="Graduate">Graduate</option>
                           <option value="Post Graduate">Post Graduate</option>
                           <option value="Under Graduate">Under Graduate</option>
                         </select>
                       </td>
                       <td><input type="number" v-model="edu.year_of_passing" class="shadow-border"/></td>
                       <td><input type="text" v-model="edu.class_per" class="shadow-border"/></td>
                       <td><input type="text" v-model="edu.maj_opt_subj" class="shadow-border"/></td>
                       <td><button type="button" class="danger-small" @click="deleteEducationRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                     </tr>
                   </tbody>
                 </table>
                 <button type="button" class="primary-small" @click="addEducationRow"><i class="fa-solid fa-plus"></i> Add Education</button>
               </div>
               <div class="table-section shadow-border">
                 <h4>External Work History</h4>
                 <table class="data-table">
                   <thead>
                     <tr>
                       <th>Company</th>
                       <th>Designation</th>
                       <th>Salary</th>
                       <th>Address</th>
                       <th>Contact</th>
                       <th>Total Experience</th>
                       <th>Actions</th>
                     </tr>
                   </thead>
                   <tbody>
                     <tr v-if="!employeeDetails.external_work_history || employeeDetails.external_work_history.length === 0">
                       <td colspan="7" style="text-align: center;">No external work history records found.</td>
                     </tr>
                     <tr v-for="(work, index) in employeeDetails.external_work_history" :key="work.name || index">
                       <td><input type="text" v-model="work.company_name" class="shadow-border"/></td>
                       <td><input type="text" v-model="work.designation" class="shadow-border"/></td>
                       <td><input type="number" v-model="work.salary" class="shadow-border"/></td>
                       <td><input type="text" v-model="work.address" class="shadow-border"/></td>
                       <td><input type="text" v-model="work.contact" class="shadow-border"/></td>
                       <td><input type="number" v-model="work.total_experience" class="shadow-border"/></td>
                       <td><button type="button" class="danger-small" @click="deleteExternalWorkHistoryRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                     </tr>
                   </tbody>
                 </table>
                 <button type="button" class="primary-small" @click="addExternalWorkHistoryRow"><i class="fa-solid fa-plus"></i> Add External Work</button>
               </div>
               <div class="table-section shadow-border">
                 <h4>Internal Work History</h4>
                 <table class="data-table">
                   <thead>
                     <tr>
                       <th>Branch</th>
                       <th>Department</th>
                       <th>Designation</th>
                       <th>From Date</th>
                       <th>To Date</th>
                       <th>Actions</th>
                     </tr>
                   </thead>
                   <tbody>
                     <tr v-if="!employeeDetails.internal_work_history || employeeDetails.internal_work_history.length === 0">
                       <td colspan="6" style="text-align: center;">No internal work history records found.</td>
                     </tr>
                     <tr v-for="(internalWork, index) in employeeDetails.internal_work_history" :key="internalWork.name || index">
                       <td>
                         <select v-model="internalWork.branch" class="shadow-border">
                           <option v-for="branch in branches" :key="branch.name" :value="branch.name">{{ branch.name }}</option>
                         </select>
                       </td>
                       <td>
                         <select v-model="internalWork.department" class="shadow-border">
                           <option v-for="department in departments" :key="department.name" :value="department.name">{{ department.name }}</option>
                         </select>
                       </td>
                       <td>
                         <select v-model="internalWork.designation" class="shadow-border">
                           <option v-for="designation in designations" :key="designation.name" :value="designation.name">{{ designation.name }}</option>
                         </select>
                       </td>
                       <td><input type="date" v-model="internalWork.from_date" class="shadow-border"/></td>
                       <td><input type="date" v-model="internalWork.to_date" class="shadow-border"/></td>
                       <td><button type="button" class="danger-small" @click="deleteInternalWorkHistoryRow(index)"><i class="fa-solid fa-trash"></i></button></td>
                     </tr>
                   </tbody>
                 </table>
                 <button type="button" class="primary-small" @click="addInternalWorkHistoryRow"><i class="fa-solid fa-plus"></i> Add Internal Work</button>
               </div>
             </template>
           </div>
           <!-- Exit Information -->
           <div class="form-section shadow-border">
             <h3><i class="fa-solid fa-sign-out-alt"></i> Exit Information</h3>
             <template v-if="isFetchingEmployee">
               <p style="text-align: center;">Loading Exit Information...</p>
             </template>
             <template v-else-if="employeeError">
               <p style="text-align: center; color: red;">Error loading exit information: {{ employeeError.message }}</p>
             </template>
             <template v-else-if="employeeDetails">
               <div class="form-grid gjs-grid-row">
                 <div class="form-group gjs-grid-column">
                   <label for="resignation_letter_date">Resignation Letter Date</label>
                   <input type="date" id="resignation_letter_date" name="resignation_letter_date" v-model="employeeDetails.resignation_letter_date" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="relieving_date">Relieving Date</label>
                   <input type="date" id="relieving_date" name="relieving_date" v-model="employeeDetails.relieving_date" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="held_on">Exit Interview Held On</label>
                   <input type="date" id="held_on" name="held_on" v-model="employeeDetails.held_on" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="new_workplace">New Workplace</label>
                   <input type="text" id="new_workplace" name="new_workplace" v-model="employeeDetails.new_workplace" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="leave_encashed">Leave Encashed?</label>
                   <select id="leave_encashed" name="leave_encashed" v-model="employeeDetails.leave_encashed" class="shadow-border">
                     <option value="Yes">Yes</option>
                     <option value="No">No</option>
                   </select>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="encashment_date">Encashment Date</label>
                   <input type="date" id="encashment_date" name="encashment_date" v-model="employeeDetails.encashment_date" class="shadow-border"/>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="reason_for_leaving">Reason for Leaving</label>
                   <textarea id="reason_for_leaving" name="reason_for_leaving" v-model="employeeDetails.reason_for_leaving" class="shadow-border"></textarea>
                 </div>
                 <div class="form-group gjs-grid-column">
                   <label for="feedback">Feedback</label>
                   <textarea id="feedback" name="feedback" v-model="employeeDetails.feedback" class="shadow-border"></textarea>
                 </div>
               </div>
             </template>
           </div>
           <!-- Form Actions -->
           <div class="form-actions gjs-grid-row">
             <button type="button" class="danger"><i class="fa-solid fa-trash"></i> Delete</button>
             <button type="button" class="secondary"><i class="fa-solid fa-times"></i> Cancel</button>
             <button type="button" class="primary" @click="updateEmployee"><i class="fa-solid fa-save"></i> Save</button>
             <!-- <button class="primary"><i class="fas fa-check-circle"></i> Confirm Save (from Chat)</button> -->
           </div>
         </div>
       </div> <!-- End middle-content -->
       <!-- Bottom Navigation -->
       <div class="bottom-nav">
         <button type="button" class="active">All Employees</button> <!-- Should be active if navigating from list -->
         <button type="button">Departments</button>
         <button type="button">Positions</button>
       </div>
     </div>
 
     <!-- Right Column (Tabs) -->
     <TabSection :active_index="1" />
   </div>
 </template>
 
 <script setup>
 import ChatHistorySection from '../components/ChatHistorySection.vue';
 import TabSection from '../components/TabSection.vue';
 import MobileHeader from '../components/MobileHeader.vue';
 import { useFrappeFetch } from "frappe-ui";
 import { useFetch } from '@vueuse/core';
 import { ref, onMounted, watch, nextTick } from 'vue';
 import { useRoute } from 'vue-router';
 
 const route = useRoute();
 const employeeId = ref(route.params.id); // Assuming route parameter is 'id'
 
 const handleFetchError = (ctx, fetchName) => {
   if (ctx.error instanceof DOMException && ctx.error.name === 'AbortError') {
     console.warn(`Fetch request for ${fetchName} aborted:`, ctx.error.message);
     // Returning undefined prevents the error from propagating to the error ref,
     // thus stopping the UI from displaying "Error loading..." for aborted requests.
     return undefined;
   }
   // For other errors, let the default onFetchError in useFrappeFetch handle it.
   // The original onFetchError will eventually set ctx.error to a FrappeError or a generic Error.
   console.error(`Error fetching ${fetchName}:`, ctx.error);
   return ctx; // Return ctx to allow the error to propagate to the error ref
 };
 
 const employeeDetails = ref({
   naming_series: '',
   name: '', // Employee Number
   first_name: '',
   middle_name: '',
   last_name: '',
   employee_name: '',
   date_of_birth: null,
   gender: '',
   salutation: '',
   image: null,
   user_id: '',
   create_user_permission: 0,
   cell_number: '',
   personal_email: '',
   company_email: '',
   current_address: '',
   permanent_address: '',
   prefered_contact_email: '',
   prefered_email: '',
   unsubscribed: 0,
   current_accommodation_type: '',
   permanent_accommodation_type: '',
   person_to_be_contacted: '',
   emergency_phone_number: '',
   relation: '',
   company: '',
   department: '',
   designation: '',
   employment_type: '',
   branch: '',
   grade: '',
   date_of_joining: null,
   contract_end_date: null,
   status: '',
   reports_to: '',
   job_applicant: '',
   scheduled_confirmation_date: null,
   final_confirmation_date: null,
   notice_number_of_days: null,
   date_of_retirement: null,
   attendance_device_id: '',
   holiday_list: '',
   default_shift: '',
   expense_approver: '',
   leave_approver: '',
   shift_request_approver: '',
   ctc: null,
   salary_currency: '',
   salary_mode: '',
   payroll_cost_center: '',
   bank_name: '',
   bank_ac_no: '',
   iban: '',
   marital_status: '',
   family_background: '',
   blood_group: '',
   health_details: '',
   health_insurance_provider: '',
   health_insurance_no: '',
   passport_number: '',
   valid_upto: null,
   date_of_issue: null,
   place_of_issue: '',
   bio: '',
   education: [],
   external_work_history: [],
   internal_work_history: [],
   resignation_letter_date: null,
   relieving_date: null,
   held_on: null,
   new_workplace: '',
   leave_encashed: '',
   encashment_date: null,
   reason_for_leaving: '',
   feedback: '',
 });
 const departments = ref([]);
 const designations = ref([]);
 const allEmployees = ref([]);
 const employmentTypes = ref([]);
 const branches = ref([]);
 const grades = ref([]);
 const holidayLists = ref([]);
 const shiftTypes = ref([]);
 const users = ref([]);
 const currencies = ref([]);
 const costCenters = ref([]);
 const healthInsuranceProviders = ref([]);
 const employeeEducation = ref([]);
 const employeeExternalWorkHistory = ref([]);
 const employeeInternalWorkHistory = ref([]);
 
 const { data: employeeData, error: employeeError, isFetching: isFetchingEmployee, execute: fetchEmployee } = useFrappeFetch(() => employeeId.value ? `/api/resource/Employee/${employeeId.value}?fields=["*"]` : null, {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   immediate: false,
   onFetchError: (ctx) => handleFetchError(ctx, 'employee details'),
 });

 const { data: departmentListData, error: departmentListError, isFetching: isFetchingDepartmentList, execute: fetchDepartmentList } = useFrappeFetch('/api/resource/Department?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'department list'),
 });

 const { data: designationListData, error: designationListError, isFetching: isFetchingDesignationList, execute: fetchDesignationList } = useFrappeFetch('/api/resource/Designation?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'designation list'),
 });

 const { data: allEmployeeListData, error: allEmployeeListError, isFetching: isFetchingAllEmployeeList, execute: fetchAllEmployeeList } = useFrappeFetch('/api/resource/Employee?fields=["name","employee_name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'all employee list'),
 });

 const { data: employmentTypeListData, error: employmentTypeListError, isFetching: isFetchingEmploymentTypeList, execute: fetchEmploymentTypeList } = useFrappeFetch('/api/resource/Employment Type?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'employment type list'),
 });

 const { data: branchListData, error: branchListError, isFetching: isFetchingBranchList, execute: fetchBranchList } = useFrappeFetch('/api/resource/Branch?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'branch list'),
 });

 const { data: gradeListData, error: gradeListError, isFetching: isFetchingGradeList, execute: fetchGradeList } = useFrappeFetch('/api/resource/Employee Grade?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'grade list'),
 });

 const { data: holidayListData, error: holidayListError, isFetching: isFetchingHolidayList, execute: fetchHolidayList } = useFrappeFetch('/api/resource/Holiday List?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'holiday list'),
 });

 const { data: shiftTypeListData, error: shiftTypeListError, isFetching: isFetchingShiftTypeList, execute: fetchShiftTypeList } = useFrappeFetch('/api/resource/Shift Type?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'shift type list'),
 });

 const { data: userListData, error: userListError, isFetching: isFetchingUserList, execute: fetchUserList } = useFrappeFetch('/api/resource/User?fields=["name", "full_name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'user list'),
 });

 const { data: currencyListData, error: currencyListError, isFetching: isFetchingCurrencyList, execute: fetchCurrencyList } = useFrappeFetch('/api/resource/Currency?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'currency list'),
 });

 const { data: costCenterListData, error: costCenterListError, isFetching: isFetchingCostCenterList, execute: fetchCostCenterList } = useFrappeFetch('/api/resource/Cost Center?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'cost center list'),
 });

 const { data: healthInsuranceProviderListData, error: healthInsuranceProviderListError, isFetching: isFetchingHealthInsuranceProviderList, execute: fetchHealthInsuranceProviderList } = useFrappeFetch('/api/resource/Employee Health Insurance?fields=["name"]&limit_page_length=1000', {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   onFetchError: (ctx) => handleFetchError(ctx, 'health insurance provider list'),
 });

 const { data: employeeEducationData, error: employeeEducationError, isFetching: isFetchingEmployeeEducation, execute: fetchEmployeeEducation } = useFrappeFetch(() => employeeId.value ? `/api/resource/Employee Education?filters=[["parent","=","${employeeId.value}"]]&fields=["*"]` : null, {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   immediate: false,
   onFetchError: (ctx) => handleFetchError(ctx, 'employee education'),
 });

 const { data: employeeExternalWorkHistoryData, error: employeeExternalWorkHistoryError, isFetching: isFetchingEmployeeExternalWorkHistory, execute: fetchEmployeeExternalWorkHistory } = useFrappeFetch(() => employeeId.value ? `/api/resource/Employee External Work History?filters=[["parent","=","${employeeId.value}"]]&fields=["*"]` : null, {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   immediate: false,
   onFetchError: (ctx) => handleFetchError(ctx, 'employee external work history'),
 });

 const { data: employeeInternalWorkHistoryData, error: employeeInternalWorkHistoryError, isFetching: isFetchingEmployeeInternalWorkHistory, execute: fetchEmployeeInternalWorkHistory } = useFrappeFetch(() => employeeId.value ? `/api/resource/Employee Internal Work History?filters=[["parent","=","${employeeId.value}"]]&fields=["*"]` : null, {
   method: 'GET',
   headers: {
     'Accept': 'application/json',
   },
   immediate: false,
   onFetchError: (ctx) => handleFetchError(ctx, 'employee internal work history'),
 });
 
 onMounted(() => {
   if (employeeId.value) {
     fetchEmployee();
     fetchEmployeeEducation();
     fetchEmployeeExternalWorkHistory();
     fetchEmployeeInternalWorkHistory();
   }
   // Fetch all dropdown data on mount
   fetchDepartmentList();
   fetchDesignationList();
   fetchAllEmployeeList();
   fetchEmploymentTypeList();
   fetchBranchList();
   fetchGradeList();
   fetchHolidayList();
   fetchShiftTypeList();
   fetchUserList();
   fetchCurrencyList();
   fetchCostCenterList();
   fetchHealthInsuranceProviderList();
 });
 
 watch(() => route.params.id, (newId) => {
   employeeId.value = newId;
   if (newId) {
     fetchEmployee();
     fetchEmployeeEducation();
     fetchEmployeeExternalWorkHistory();
     fetchEmployeeInternalWorkHistory();
   } else {
     // Reset employeeDetails for new employee creation
     employeeDetails.value = {
       naming_series: '',
       name: '', // Employee Number
       first_name: '',
       middle_name: '',
       last_name: '',
       employee_name: '',
       date_of_birth: null,
       gender: '',
       salutation: '',
       image: null,
       user_id: '',
       create_user_permission: 0,
       cell_number: '',
       personal_email: '',
       company_email: '',
       current_address: '',
       permanent_address: '',
       prefered_contact_email: '',
       prefered_email: '',
       unsubscribed: 0,
       current_accommodation_type: '',
       permanent_accommodation_type: '',
       person_to_be_contacted: '',
       emergency_phone_number: '',
       relation: '',
       company: '',
       department: '',
       designation: '',
       employment_type: '',
       branch: '',
       grade: '',
       date_of_joining: null,
       contract_end_date: null,
       status: '',
       reports_to: '',
       job_applicant: '',
       scheduled_confirmation_date: null,
       final_confirmation_date: null,
       notice_number_of_days: null,
       date_of_retirement: null,
       attendance_device_id: '',
       holiday_list: '',
       default_shift: '',
       expense_approver: '',
       leave_approver: '',
       shift_request_approver: '',
       ctc: null,
       salary_currency: '',
       salary_mode: '',
       payroll_cost_center: '',
       bank_name: '',
       bank_ac_no: '',
       iban: '',
       marital_status: '',
       family_background: '',
       blood_group: '',
       health_details: '',
       health_insurance_provider: '',
       health_insurance_no: '',
       passport_number: '',
       valid_upto: null,
       date_of_issue: null,
       place_of_issue: '',
       bio: '',
       education: [],
       external_work_history: [],
       internal_work_history: [],
       resignation_letter_date: null,
       relieving_date: null,
       held_on: null,
       new_workplace: '',
       leave_encashed: '',
       encashment_date: null,
       reason_for_leaving: '',
       feedback: '',
     };
   }
   // Re-fetch all dropdown data when employeeId changes
   fetchDepartmentList();
   fetchDesignationList();
   fetchAllEmployeeList();
   fetchEmploymentTypeList();
   fetchBranchList();
   fetchGradeList();
   fetchHolidayList();
   fetchShiftTypeList();
   fetchUserList();
   fetchCurrencyList();
   fetchCostCenterList();
   fetchHealthInsuranceProviderList();
 });
 
 watch(employeeData, (newData) => {
   if (newData) {
     employeeDetails.value = newData;
     console.log("Employee Details data updated:", employeeDetails.value);
   } else {
     // If no data, ensure employeeDetails is an empty object with default values
     employeeDetails.value = {
       naming_series: '',
       name: '', // Employee Number
       first_name: '',
       middle_name: '',
       last_name: '',
       employee_name: '',
       date_of_birth: null,
       gender: '',
       salutation: '',
       image: null,
       user_id: '',
       create_user_permission: 0,
       cell_number: '',
       personal_email: '',
       company_email: '',
       current_address: '',
       permanent_address: '',
       prefered_contact_email: '',
       prefered_email: '',
       unsubscribed: 0,
       current_accommodation_type: '',
       permanent_accommodation_type: '',
       person_to_be_contacted: '',
       emergency_phone_number: '',
       relation: '',
       company: '',
       department: '',
       designation: '',
       employment_type: '',
       branch: '',
       grade: '',
       date_of_joining: null,
       contract_end_date: null,
       status: '',
       reports_to: '',
       job_applicant: '',
       scheduled_confirmation_date: null,
       final_confirmation_date: null,
       notice_number_of_days: null,
       date_of_retirement: null,
       attendance_device_id: '',
       holiday_list: '',
       default_shift: '',
       expense_approver: '',
       leave_approver: '',
       shift_request_approver: '',
       ctc: null,
       salary_currency: '',
       salary_mode: '',
       payroll_cost_center: '',
       bank_name: '',
       bank_ac_no: '',
       iban: '',
       marital_status: '',
       family_background: '',
       blood_group: '',
       health_details: '',
       health_insurance_provider: '',
       health_insurance_no: '',
       passport_number: '',
       valid_upto: null,
       date_of_issue: null,
       place_of_issue: '',
       bio: '',
       education: [],
       external_work_history: [],
       internal_work_history: [],
       resignation_letter_date: null,
       relieving_date: null,
       held_on: null,
       new_workplace: '',
       leave_encashed: '',
       encashment_date: null,
       reason_for_leaving: '',
       feedback: '',
     };
     console.log("Employee Details data is null or empty, initializing to empty object with defaults.");
   }
 }, { immediate: true });

 watch(employeeEducationData, (newData) => {
   if (newData && Array.isArray(newData)) {
     employeeDetails.value.education = newData;
     console.log("Employee Education data updated:", employeeDetails.value.education);
   } else {
     employeeDetails.value.education = [];
     console.log("Employee Education data is null or not an array.");
   }
 }, { immediate: true });

 watch(employeeExternalWorkHistoryData, (newData) => {
   if (newData && Array.isArray(newData)) {
     employeeDetails.value.external_work_history = newData;
     console.log("Employee External Work History data updated:", employeeDetails.value.external_work_history);
   } else {
     employeeDetails.value.external_work_history = [];
     console.log("Employee External Work History data is null or not an array.");
   }
 }, { immediate: true });

 watch(employeeInternalWorkHistoryData, (newData) => {
   if (newData && Array.isArray(newData)) {
     employeeDetails.value.internal_work_history = newData;
     console.log("Employee Internal Work History data updated:", employeeDetails.value.internal_work_history);
   } else {
     employeeDetails.value.internal_work_history = [];
     console.log("Employee Internal Work History data is null or not an array.");
   }
 }, { immediate: true });
 
 watch(departmentListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     departments.value = newData;
     console.log("Department List data updated for dropdown:", departments.value);
   } else {
     departments.value = [];
     console.log("Department List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(designationListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     designations.value = newData;
     console.log("Designation List data updated for dropdown:", designations.value);
   } else {
     designations.value = [];
     console.log("Designation List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(allEmployeeListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     allEmployees.value = newData;
     console.log("All Employee List data updated for dropdown:", allEmployees.value);
   } else {
     allEmployees.value = [];
     console.log("All Employee List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(employmentTypeListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     employmentTypes.value = newData;
     console.log("Employment Type List data updated for dropdown:", employmentTypes.value);
   } else {
     employmentTypes.value = [];
     console.log("Employment Type List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(branchListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     branches.value = newData;
     console.log("Branch List data updated for dropdown:", branches.value);
   } else {
     branches.value = [];
     console.log("Branch List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(gradeListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     grades.value = newData;
     console.log("Grade List data updated for dropdown:", grades.value);
   } else {
     grades.value = [];
     console.log("Grade List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(holidayListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     holidayLists.value = newData;
     console.log("Holiday List data updated for dropdown:", holidayLists.value);
   } else {
     holidayLists.value = [];
     console.log("Holiday List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(shiftTypeListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     shiftTypes.value = newData;
     console.log("Shift Type List data updated for dropdown:", shiftTypes.value);
   } else {
     shiftTypes.value = [];
     console.log("Shift Type List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(userListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     users.value = newData;
     console.log("User List data updated for dropdown:", users.value);
   } else {
     users.value = [];
     console.log("User List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(currencyListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     currencies.value = newData;
     console.log("Currency List data updated for dropdown:", currencies.value);
   } else {
     currencies.value = [];
     console.log("Currency List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(costCenterListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     costCenters.value = newData;
     console.log("Cost Center List data updated for dropdown:", costCenters.value);
   } else {
     costCenters.value = [];
     console.log("Cost Center List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(healthInsuranceProviderListData, (newData) => {
   if (newData && Array.isArray(newData)) {
     healthInsuranceProviders.value = newData;
     console.log("Health Insurance Provider List data updated for dropdown:", healthInsuranceProviders.value);
   } else {
     healthInsuranceProviders.value = [];
     console.log("Health Insurance Provider List data for dropdown is null or not an array.");
   }
 }, { immediate: true });
 
 watch(employeeError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employeeError.value = null; // Clear the error to prevent UI display
   } else if (newError) {
     console.error("Error fetching employee details:", newError);
   }
 });

 watch(departmentListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     departmentListError.value = null;
   } else if (newError) {
     console.error("Error fetching department list for dropdown:", newError);
   }
 });

 watch(designationListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     designationListError.value = null;
   } else if (newError) {
     console.error("Error fetching designation list for dropdown:", newError);
   }
 });

 watch(allEmployeeListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     allEmployeeListError.value = null;
   } else if (newError) {
     console.error("Error fetching all employee list for dropdown:", newError);
   }
 });

 watch(employmentTypeListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employmentTypeListError.value = null;
   } else if (newError) {
     console.error("Error fetching employment type list for dropdown:", newError);
   }
 });

 watch(branchListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     branchListError.value = null;
   } else if (newError) {
     console.error("Error fetching branch list for dropdown:", newError);
   }
 });

 watch(gradeListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     gradeListError.value = null;
   } else if (newError) {
     console.error("Error fetching grade list for dropdown:", newError);
   }
 });

 watch(holidayListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     holidayListError.value = null;
   } else if (newError) {
     console.error("Error fetching holiday list for dropdown:", newError);
   }
 });

 watch(shiftTypeListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     shiftTypeListError.value = null;
   } else if (newError) {
     console.error("Error fetching shift type list for dropdown:", newError);
   }
 });

 watch(userListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     userListError.value = null;
   } else if (newError) {
     console.error("Error fetching user list for dropdown:", newError);
   }
 });

 watch(currencyListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     currencyListError.value = null;
   } else if (newError) {
     console.error("Error fetching currency list for dropdown:", newError);
   }
 });

 watch(costCenterListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     costCenterListError.value = null;
   } else if (newError) {
     console.error("Error fetching cost center list for dropdown:", newError);
   }
 });

 watch(healthInsuranceProviderListError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     healthInsuranceProviderListError.value = null;
   } else if (newError) {
     console.error("Error fetching health insurance provider list for dropdown:", newError);
   }
 });

 watch(employeeEducationError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employeeEducationError.value = null;
   } else if (newError) {
     console.error("Error fetching employee education:", newError);
   }
 });

 watch(employeeExternalWorkHistoryError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employeeExternalWorkHistoryError.value = null;
   } else if (newError) {
     console.error("Error fetching employee external work history:", newError);
   }
 });

 watch(employeeInternalWorkHistoryError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employeeInternalWorkHistoryError.value = null;
   } else if (newError) {
     console.error("Error fetching employee internal work history:", newError);
   }
 });

 watch(employeeEducationError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employeeEducationError.value = null;
   } else if (newError) {
     console.error("Error fetching employee education:", newError);
   }
 });

 watch(employeeExternalWorkHistoryError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employeeExternalWorkHistoryError.value = null;
   } else if (newError) {
     console.error("Error fetching employee external work history:", newError);
   }
 });

 watch(employeeInternalWorkHistoryError, (newError) => {
   if (newError instanceof DOMException && newError.name === 'AbortError') {
     employeeInternalWorkHistoryError.value = null;
   } else if (newError) {
     console.error("Error fetching employee internal work history:", newError);
   }
 });

 const updateEmployeeData = ref(null);
 const updateEmployeeError = ref(null);
 const isUpdatingEmployee = ref(false);
 
 watch(updateEmployeeData, (newData) => {
   if (newData) {
     console.log("Employee updated successfully:", newData);
     // Optionally, refetch employee details to ensure UI is up-to-date
     fetchEmployee();
   }
 });
 
 watch(updateEmployeeError, (newError) => {
   if (newError) {
     console.error("Error updating employee:", newError);
     alert("Error updating employee: " + newError.message);
   }
 });
 
 const updateEmployee = async () => {
   if (!employeeDetails.value || !employeeDetails.value.name) {
     alert("No employee selected or employee name is missing.");
     return;
   }

   isUpdatingEmployee.value = true;
   updateEmployeeError.value = null;

   try {
     const url = `/api/resource/Employee/${employeeDetails.value.name}`;
     const bodyContent = JSON.stringify(employeeDetails.value);

     console.log("Sending employeeDetails for update:", employeeDetails.value);
     console.log("JSON stringified body:", bodyContent);

     const csrfToken = window.csrf_token !== '{{ csrf_token }}' ? window.csrf_token : null;
     const headers = {
       'Accept': 'application/json',
       'Content-Type': 'application/json',
     };

     if (csrfToken) {
       headers['X-Frappe-CSRF-Token'] = csrfToken;
     }

     const response = await fetch(url, {
       method: 'PUT',
       headers: headers,
       body: bodyContent,
     });

     if (!response.ok) {
       let errorData = await response.json();
       throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
     }

     const data = await response.json();
     updateEmployeeData.value = data;
     console.log("Employee updated successfully:", data);
     fetchEmployee(); // Refetch employee details to ensure UI is up-to-date
     window.location.reload(); // Reload the page after successful update

   } catch (error) {
     updateEmployeeError.value = error;
     console.error("Error updating employee:", error);
     alert("Error updating employee: " + error.message);
   } finally {
     isUpdatingEmployee.value = false;
   }
 };

 const addEducationRow = () => {
   if (!employeeDetails.value.education) {
     employeeDetails.value.education = [];
   }
   employeeDetails.value.education.push({
     school_univ: '',
     qualification: '',
     level: '',
     year_of_passing: null,
     class_per: '',
     maj_opt_subj: '',
     // Frappe child table fields
     doctype: 'Employee Education',
     parentfield: 'education',
     parenttype: 'Employee',
     idx: employeeDetails.value.education.length + 1,
     // Remove temporary name for new rows, Frappe will assign it on save
   });
 };

 const deleteEducationRow = (index) => {
   employeeDetails.value.education.splice(index, 1);
 };

 const addExternalWorkHistoryRow = () => {
   if (!employeeDetails.value.external_work_history) {
     employeeDetails.value.external_work_history = [];
   }
   employeeDetails.value.external_work_history.push({
     company_name: '',
     designation: '',
     salary: null,
     address: '',
     contact: '',
     total_experience: null,
     // Frappe child table fields
     doctype: 'Employee External Work History',
     parentfield: 'external_work_history',
     parenttype: 'Employee',
     idx: employeeDetails.value.external_work_history.length + 1,
     // Remove temporary name for new rows, Frappe will assign it on save
   });
 };

 const deleteExternalWorkHistoryRow = (index) => {
   employeeDetails.value.external_work_history.splice(index, 1);
 };

 const addInternalWorkHistoryRow = () => {
   if (!employeeDetails.value.internal_work_history) {
     employeeDetails.value.internal_work_history = [];
   }
   employeeDetails.value.internal_work_history.push({
     branch: '',
     department: '',
     designation: '',
     from_date: null,
     to_date: null,
     // Frappe child table fields
     doctype: 'Employee Internal Work History',
     parentfield: 'internal_work_history',
     parenttype: 'Employee',
     idx: employeeDetails.value.internal_work_history.length + 1,
     // Remove temporary name for new rows, Frappe will assign it on save
   });
 };

 const deleteInternalWorkHistoryRow = (index) => {
   employeeDetails.value.internal_work_history.splice(index, 1);
 };
</script>

<style scoped>
.table-section {
 margin-top: 20px; /* Adjust as needed */
 margin-bottom: 20px; /* Adjust as needed */
 padding: 10px;
 overflow-x: scroll;
}
</style>