import { createRouter, createWebHistory } from 'vue-router';

// Import views here (we will add them later)
import ApplicationFormView from '../views/ApplicationFormView.vue';
import DepartmentDetailsView from '../views/DepartmentDetailsView.vue';
import DepartmentListView from '../views/DepartmentListView.vue';
import EmployeeListView from '../views/EmployeeListView.vue';
import EmployeeProfileView from '../views/EmployeeProfileView.vue';
import InterviewFormView from '../views/InterviewFormView.vue';
import InterviewListView from '../views/InterviewListView.vue';
import JobOpeningFormView from '../views/JobOpeningFormView.vue';
import JobOpeningDetailsView from '../views/JobOpeningDetailsView.vue';
import JobOpeningListView from '../views/JobOpeningListView.vue';
import PerformanceFormView from '../views/PerformanceFormView.vue';
import PerformanceListView from '../views/PerformanceListView.vue';
import PositionDetailsView from '../views/PositionDetailsView.vue';
import PositionListView from '../views/PositionListView.vue';
import ResignationFormView from '../views/ResignationFormView.vue';
import ResignationListView from '../views/ResignationListView.vue';
import ConversationView from '../views/ConversationView.vue';
import MainView from '../views/MainView.vue';
import AppraisalListView from '../views/AppraisalListView.vue';
import AppraisalDetailsView from '../views/AppraisalDetailsView.vue';
import AppraisalTemplateListView from '../views/AppraisalTemplateListView.vue';
import AppraisalTemplateDetailsView from '../views/AppraisalTemplateDetailsView.vue';
import GoalListView from '../views/GoalListView.vue';
import GoalDetailsView from '../views/GoalDetailsView.vue';
import KRAListView from '../views/KRAListView.vue';
import KRADetailsView from '../views/KRADetailsView.vue';
import AppraisalCycleListView from '../views/AppraisalCycleListView.vue';
import AppraisalCycleDetailsView from '../views/AppraisalCycleDetailsView.vue';
import EmployeePerformanceFeedbackListView from '../views/EmployeePerformanceFeedbackListView.vue';
import EmployeePerformanceFeedbackDetailsView from '../views/EmployeePerformanceFeedbackDetailsView.vue';
import StaffingPlanListView from '../views/StaffingPlanListView.vue';
import StaffingPlanDetailsView from '../views/StaffingPlanDetailsView.vue';
import JobRequisitionListView from '../views/JobRequisitionListView.vue';
import JobRequisitionDetailsView from '../views/JobRequisitionDetailsView.vue';
import JobApplicantListView from '../views/JobApplicantListView.vue';
import JobApplicantDetailsView from '../views/JobApplicantDetailsView.vue';
import InterviewTypeListView from '../views/InterviewTypeListView.vue';
import InterviewTypeDetailsView from '../views/InterviewTypeDetailsView.vue';
import InterviewRoundListView from '../views/InterviewRoundListView.vue';
import InterviewRoundDetailsView from '../views/InterviewRoundDetailsView.vue';
import InterviewFeedbackListView from '../views/InterviewFeedbackListView.vue';
import InterviewFeedbackDetailsView from '../views/InterviewFeedbackDetailsView.vue';
import JobOfferListView from '../views/JobOfferListView.vue';
import JobOfferDetailsView from '../views/JobOfferDetailsView.vue';
import AppointmentLetterListView from '../views/AppointmentLetterListView.vue';
import AppointmentLetterDetailsView from '../views/AppointmentLetterDetailsView.vue';
import EmployeeReferralListView from '../views/EmployeeReferralListView.vue';
import EmployeeReferralDetailsView from '../views/EmployeeReferralDetailsView.vue';


import RouterView from '../views/RouterView.vue';

const routes = [
  // Define routes here
  {
    path: '/',
    name: 'main',
    component: MainView
  },
  {
    path: '/router-view',
    name: 'router-view',
    component: RouterView
  },
  {
    path: '/conversation/:name',
    name: 'conversation',
    component: ConversationView
  },
  {
    path: '/application-form',
    name: 'application-form',
    component: ApplicationFormView
  },
  {
    path: '/department-details/:name',
    name: 'department-details',
    component: DepartmentDetailsView
  },
  {
    path: '/department-list',
    name: 'department-list',
    component: DepartmentListView
  },
  {
    path: '/employee-list',
    name: 'employee-list',
    component: EmployeeListView
  },
  {
    path: '/employee-profile/:id',
    name: 'employee-profile',
    component: EmployeeProfileView
  },
  {
    path: '/interview-form',
    name: 'interview-form',
    component: InterviewFormView
  },
  {
    path: '/interview-list',
    name: 'interview-list',
    component: InterviewListView
  },
  {
    path: '/job-opening-details/:name?',
    name: 'job-opening-details',
    component: JobOpeningDetailsView
  },
  {
    path: '/job-opening-list',
    name: 'job-opening-list',
    component: JobOpeningListView
  },
  {
    path: '/performance-form',
    name: 'performance-form',
    component: PerformanceFormView
  },
  {
    path: '/performance-list',
    name: 'performance-list',
    component: PerformanceListView
  },
  {
    path: '/staffing-plan-list',
    name: 'staffing-plan-list',
    component: StaffingPlanListView
  },
  {
    path: '/staffing-plan-details/:name?',
    name: 'staffing-plan-details',
    component: StaffingPlanDetailsView
  },
  {
    path: '/staffing-plan-form',
    name: 'staffing-plan-form',
    component: StaffingPlanDetailsView
  },
  {
    path: '/job-requisition-list',
    name: 'job-requisition-list',
    component: JobRequisitionListView
  },
  {
    path: '/job-requisition-details/:name?',
    name: 'job-requisition-details',
    component: JobRequisitionDetailsView
  },
  {
    path: '/job-requisition-form',
    name: 'job-requisition-form',
    component: JobRequisitionDetailsView
  },
  {
    path: '/job-applicant-list',
    name: 'job-applicant-list',
    component: JobApplicantListView
  },
  {
    path: '/job-applicant-details/:name?',
    name: 'job-applicant-details',
    component: JobApplicantDetailsView
  },
  {
    path: '/job-applicant-form',
    name: 'job-applicant-form',
    component: JobApplicantDetailsView
  },
  {
    path: '/interview-type-list',
    name: 'interview-type-list',
    component: InterviewTypeListView
  },
  {
    path: '/interview-type-details/:name?',
    name: 'interview-type-details',
    component: InterviewTypeDetailsView
  },
  {
    path: '/interview-type-form',
    name: 'interview-type-form',
    component: InterviewTypeDetailsView
  },
  {
    path: '/interview-round-list',
    name: 'interview-round-list',
    component: InterviewRoundListView
  },
  {
    path: '/interview-round-details/:name?',
    name: 'interview-round-details',
    component: InterviewRoundDetailsView
  },
  {
    path: '/interview-round-form',
    name: 'interview-round-form',
    component: InterviewRoundDetailsView
  },
  {
    path: '/interview-feedback-list',
    name: 'interview-feedback-list',
    component: InterviewFeedbackListView
  },
  {
    path: '/interview-feedback-details/:name?',
    name: 'interview-feedback-details',
    component: InterviewFeedbackDetailsView
  },
  {
    path: '/interview-feedback-form',
    name: 'interview-feedback-form',
    component: InterviewFeedbackDetailsView
  },
  {
    path: '/job-offer-list',
    name: 'job-offer-list',
    component: JobOfferListView
  },
  {
    path: '/job-offer-details/:name?',
    name: 'job-offer-details',
    component: JobOfferDetailsView
  },
  {
    path: '/job-offer-form',
    name: 'job-offer-form',
    component: JobOfferDetailsView
  },
  {
    path: '/appointment-letter-list',
    name: 'appointment-letter-list',
    component: AppointmentLetterListView
  },
  {
    path: '/appointment-letter-details/:name?',
    name: 'appointment-letter-details',
    component: AppointmentLetterDetailsView
  },
  {
    path: '/appointment-letter-form',
    name: 'appointment-letter-form',
    component: AppointmentLetterDetailsView
  },
  {
    path: '/employee-referral-list',
    name: 'employee-referral-list',
    component: EmployeeReferralListView
  },
  {
    path: '/employee-referral-details/:name?',
    name: 'employee-referral-details',
    component: EmployeeReferralDetailsView
  },
  {
    path: '/employee-referral-form',
    name: 'employee-referral-form',
    component: EmployeeReferralDetailsView
  },
  {
    path: '/appraisal-list',
    name: 'appraisal-list',
    component: AppraisalListView
  },
  {
    path: '/appraisal-details/:name?',
    name: 'appraisal-details',
    component: AppraisalDetailsView
  },
  {
    path: '/appraisal-form',
    name: 'appraisal-form',
    component: AppraisalDetailsView
  },
  {
    path: '/appraisal-template-list',
    name: 'appraisal-template-list',
    component: AppraisalTemplateListView
  },
  {
    path: '/appraisal-template-details/:name?',
    name: 'appraisal-template-details',
    component: AppraisalTemplateDetailsView
  },
  {
    path: '/appraisal-template-form',
    name: 'appraisal-template-form',
    component: AppraisalTemplateDetailsView
  },
  {
    path: '/goal-list',
    name: 'goal-list',
    component: GoalListView
  },
  {
    path: '/goal-details/:name?',
    name: 'goal-details',
    component: GoalDetailsView
  },
  {
    path: '/goal-form',
    name: 'goal-form',
    component: GoalDetailsView
  },
  {
    path: '/kra-list',
    name: 'kra-list',
    component: KRAListView
  },
  {
    path: '/kra-details/:name?',
    name: 'kra-details',
    component: KRADetailsView
  },
  {
    path: '/kra-form',
    name: 'kra-form',
    component: KRADetailsView
  },
  {
    path: '/appraisal-cycle-list',
    name: 'appraisal-cycle-list',
    component: AppraisalCycleListView
  },
  {
    path: '/appraisal-cycle-details/:name?',
    name: 'appraisal-cycle-details',
    component: AppraisalCycleDetailsView
  },
  {
    path: '/appraisal-cycle-form',
    name: 'appraisal-cycle-form',
    component: AppraisalCycleDetailsView
  },
  {
    path: '/employee-performance-feedback-list',
    name: 'employee-performance-feedback-list',
    component: EmployeePerformanceFeedbackListView
  },
  {
    path: '/employee-performance-feedback-details/:name?',
    name: 'employee-performance-feedback-details',
    component: EmployeePerformanceFeedbackDetailsView
  },
  {
    path: '/employee-performance-feedback-form',
    name: 'employee-performance-feedback-form',
    component: EmployeePerformanceFeedbackDetailsView
  },
  {
    path: '/position-details/:name',
    name: 'position-details',
    component: PositionDetailsView
  },
  {
    path: '/position-list',
    name: 'position-list',
    component: PositionListView
  },
  {
    path: '/resignation-form',
    name: 'resignation-form',
    component: ResignationFormView
  },
  {
    path: '/resignation-list',
    name: 'resignation-list',
    component: ResignationListView
  },
  {
    path: '/chain-of-action/:name',
    name: 'chain-of-action-view',
    component: ConversationView
  }
];
 
const router = createRouter({
  history: createWebHistory('/hrms_ai_agents'), // Set base path for Frappe access
  routes
});

export default router;