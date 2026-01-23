# Product Requirements Document: Frontend Activity Submission Feature

## Document Metadata
- **Title:** Frontend Activity Submission and Feedback Display Feature
- **Author:** Development Team
- **Date:** 2026-01-23
- **Status:** Draft
- **Version:** 1.1
- **Stakeholders:** Development Team, Product Owner, Frontend Developers
- **Related Documents:** `activity_submission_prd.md` (Backend PRD)

---

## 1. Executive Summary

This feature enables users to submit activity descriptions directly from the home page through a dedicated activity submission section. Users can type in their workout descriptions, submit them for verification, and immediately view feedback about which tasks were completed, points earned, and precise clues for tasks that are close but not fully completed. The feature integrates seamlessly with the existing bingo card display, providing a complete user experience for tracking fitness activities and completing bingo challenges.

**Key Metrics:**
- Activity submission form completion rate > 90%
- Average time to submit activity < 30 seconds
- User engagement: > 70% of users submit at least one activity per week
- Feedback clarity: > 85% of users understand feedback messages without confusion
- Mobile responsiveness: Feature works seamlessly on mobile devices (screen width ≥ 320px)

---

## 2. Problem Statement

### 2.1 Current State
- Users can view their bingo cards but have no way to submit activities from the frontend
- No user interface exists for entering activity descriptions
- Users cannot see immediate feedback after submitting activities
- Activity submission requires direct API calls (not user-friendly)
- No visual feedback about task completion or points earned
- Users cannot see which tasks were completed or receive clues for close matches

### 2.2 User Impact
- **Affected Users:** All users of the Hidden Gym Bingo application
- **Impact Severity:** High - Core functionality missing from user interface
- **Frequency:** Daily - Users need to submit activities regularly to complete bingo cards
- **User Frustration:** Users cannot interact with the activity submission feature without technical knowledge

### 2.3 Business Impact
- Without frontend implementation, users cannot access the activity submission feature
- Reduces user engagement and retention
- Missing critical user experience component of the gamification loop
- Backend API exists but is not accessible to end users

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
- Enable users to submit activity descriptions through an intuitive web interface
- Display immediate, clear feedback after activity submission
- Show which tasks were completed and points earned
- Display precise clues when activities are close to completing tasks
- Integrate seamlessly with existing bingo card display
- Provide responsive design that works on desktop and mobile devices
- Create a user-friendly experience that encourages regular activity submissions

### 3.2 Success Metrics
- **Primary Metrics:**
  - Activity submission form usage: 70%+ of active users submit at least one activity per week
  - Form completion rate: 90%+ of users who start filling the form complete submission
  - Average submission time: < 30 seconds from page load to successful submission
  - User satisfaction: > 85% of users find feedback messages clear and helpful
  - Mobile usability: Feature works seamlessly on devices with screen width ≥ 320px
- **Secondary Metrics:**
  - Error rate: < 5% of submissions result in user-facing errors
  - Page load time: Activity submission section loads in < 1 second
- **Success Definition:** Feature is successful when users can easily submit activities, understand feedback, and are motivated to continue using the feature regularly.

### 3.3 Non-Goals
- Activity history view (separate feature, can be added later)
- Editing or deleting submitted activities
- Activity photo uploads or file attachments
- Real-time validation during typing (only validate on submit)
- Auto-save draft activities
- Multi-language support in initial version
- Offline support or service workers
- Push notifications for task completion

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **Active Gym User:** Regularly works out and wants quick, easy way to log activities and see progress
- **Casual Fitness Enthusiast:** Needs simple interface to submit activities without complexity
- **Mobile User:** Primarily uses mobile device and needs responsive, touch-friendly interface

### 4.2 User Stories
- As a user, I want to see an activity submission section on my home page so that I can easily submit activities without navigating away
- As a user, I want to type my activity description in a text area so that I can describe my workout naturally
- As a user, I want to see a character/word counter so that I know how much I can write
- As a user, I want to click a submit button to send my activity so that verification happens automatically
- As a user, I want to see a loading indicator while my activity is being verified so that I know the system is processing
- As a user, I want to see immediate feedback after submission so that I know which tasks were completed
- As a user, I want to see points earned displayed prominently so that I can track my progress
- As a user, I want to see precise clues when my activity is close to completing a task so that I know what to adjust
- As a user, I want to see error messages if something goes wrong so that I understand what happened
- As a user, I want the form to be accessible on mobile devices so that I can submit activities from anywhere

### 4.3 Key Use Cases

1. **Use Case 1: Successful Activity Submission with Task Completion**
   - Scenario: User completes a 5km run and wants to submit it
   - Steps:
     1. User navigates to home page (bingo card is displayed)
     2. User scrolls to activity submission section
     3. User types activity description: "I ran 5km today"
     4. User sees word counter showing "7 words" (within 300 word limit)
     5. User clicks "Submit Activity" button
     6. System shows loading spinner/indicator
     7. System calls backend API to submit activity
     8. System receives response indicating task completed
     9. System displays success message: "Great! You completed 1 task and earned 10 points!"
     10. System shows which task was completed
     11. System updates bingo card display (task marked as completed)
     12. System updates total points display
     13. System clears activity description field
   - Expected Outcome: User sees clear confirmation, bingo card updates, points increase, form is ready for next submission

2. **Use Case 2: Activity Submission with Close Match (Precise Clue)**
   - Scenario: User runs 4km but task requires 5km
   - Steps:
     1. User types: "I ran 4km today"
     2. User submits activity
     3. System shows loading indicator
     4. System receives response with close match feedback
     5. System displays: "Activity logged! You're close to completing a task."
     6. System shows precise clue: "You're close! The task requires running 5km, but you ran 4km. Try running 1 more kilometer to complete this task."
     7. System shows which task this applies to
     8. System clears form for next submission
   - Expected Outcome: User understands they're close, receives actionable clue, motivated to try again

3. **Use Case 3: Activity Submission Fulfilling Multiple Tasks**
   - Scenario: User's activity matches multiple tasks
   - Steps:
     1. User submits: "I did 3 sets of 10 pull-ups and then ran 5km"
     2. System processes and receives response with multiple completed tasks
     3. System displays: "Excellent! You completed 2 tasks and earned 20 points!"
     4. System lists all completed tasks
     5. System shows feedback for each task
     6. System updates bingo card (multiple squares marked complete)
     7. System updates total points
   - Expected Outcome: User sees all completed tasks clearly, understands total points earned

4. **Use Case 4: Activity Submission with No Task Matches**
   - Scenario: User submits activity that doesn't match any tasks
   - Steps:
     1. User submits: "I did 20 minutes of stretching"
     2. System processes submission
     3. System displays: "Activity logged! Your activity didn't complete any tasks this time, but keep trying!"
     4. System shows general feedback
     5. System clears form
   - Expected Outcome: User understands activity was saved but no tasks completed, encouraged to keep trying

5. **Use Case 5: Form Validation Errors**
   - Scenario: User tries to submit empty form or exceeds word limit
   - Steps:
     1. User clicks submit without entering description
     2. System shows error: "Please enter an activity description."
     3. System highlights the text area
     4. User types description exceeding 300 words
     5. System shows error: "Activity description must be 300 words or less. You have 305 words."
     6. System prevents submission until fixed
   - Expected Outcome: User understands validation errors and can fix them easily

6. **Use Case 6: Network Error Handling**
   - Scenario: User submits activity but network request fails
   - Steps:
     1. User submits activity
     2. System shows loading indicator
     3. Network request fails (timeout, connection error)
     4. System displays error: "Unable to submit activity. Please check your connection and try again."
     5. System keeps activity description in form (not cleared)
     6. User can retry submission
   - Expected Outcome: User understands error, can retry without losing their input

---

## 5. Requirements

### 5.1 Functional Requirements

- **FR-1:** System must display an activity submission section on the home page below the bingo card
- **FR-2:** System must provide a text area for activity description input (multi-line, resizable)
- **FR-3:** System must display a word counter showing current word count and maximum (e.g., "45 / 300 words"). Word counter must update in real-time as user types (on input event).
- **FR-4:** System must provide a "Submit Activity" button to trigger submission
- **FR-5:** System must show a loading indicator (spinner or progress bar) during activity verification. Loading indicator replaces submit button text or overlays the button. Submit button must be disabled during loading state.
- **FR-6:** System must disable the submit button and text area during submission to prevent duplicate submissions
- **FR-7:** System must display success feedback when activity is submitted successfully
- **FR-8:** System must display which tasks were completed (task descriptions or square IDs)
- **FR-9:** System must display total points earned for the submission
- **FR-10:** System must display precise clues when activities are close to completing tasks
- **FR-11:** System must display verification results for relevant tasks: all completed tasks, all tasks with precise clues (close matches), and a summary message if no tasks were completed. Full verification results for all tasks are available in the response but only relevant results are displayed to avoid overwhelming the user.
- **FR-12:** System must automatically update the bingo card display after successful submission by calling the existing `loadBingoCard()` function to refresh the card and mark completed tasks visually
- **FR-13:** System must update total points display in bingo card section after submission
- **FR-14:** System must clear the activity description field after successful submission. Feedback area must also be cleared when a new submission starts, showing only the most recent feedback after submission completes.
- **FR-15:** System must display error messages for validation failures (empty description, word limit exceeded). Error messages replace any existing feedback. Only one message type (success or error) is shown at a time.
- **FR-16:** System must display error messages for API errors (network errors, server errors, user not found). Error messages replace any existing feedback. Only one message type (success or error) is shown at a time.
- **FR-17:** System must preserve activity description in form when submission fails (allow retry)
- **FR-18:** System must validate description length client-side before submission (max 300 words)
- **FR-19:** System must prevent submission of empty or whitespace-only descriptions
- **FR-20:** System must format feedback messages in a clear, readable format
- **FR-21:** System must handle responses with multiple completed tasks
- **FR-22:** System must handle responses with multiple precise clues
- **FR-23:** System must integrate with existing bingo card display and update it dynamically
- **FR-24:** System must maintain scroll position or scroll to feedback after submission (user preference)

### 5.2 Non-Functional Requirements

- **Performance:**
  - Activity submission section must load in < 1 second
  - Form interactions (typing, validation) must feel instant (< 100ms response)
  - API call timeout: 10 seconds (show error if exceeded)
  - Smooth animations for loading states and feedback display (< 300ms transitions)
- **Security:**
  - Sanitize user input before display to prevent XSS attacks
  - Validate all input client-side and server-side
  - Use HTTPS for all API calls
- **Compatibility:**
  - Support modern browsers: Chrome (latest 2 versions), Firefox (latest 2 versions), Safari (latest 2 versions), Edge (latest 2 versions)
  - Mobile responsive: Works on screen widths from 320px to 1920px+
  - Touch-friendly: Buttons and inputs have adequate touch targets (min 44x44px)
  - JavaScript required: Feature requires JavaScript to function. Users without JavaScript enabled will see a message prompting them to enable JavaScript
- **Reliability:**
  - Handle network errors gracefully (show user-friendly messages)
  - Handle API errors gracefully (show appropriate error messages)
  - Prevent duplicate submissions (disable button during submission)
  - Maintain form state during errors (don't lose user input)
- **Usability:**
  - Clear visual hierarchy: Submission section is distinct from bingo card
  - Intuitive form layout: Label, input, button in logical order
  - Clear feedback: Success and error messages are prominent and understandable
  - Helpful validation: Real-time word count, clear error messages
  - Consistent styling with existing bingo card design

### 5.3 Technical Constraints

- Must integrate with existing frontend codebase (HTML, CSS, JavaScript)
- Must use existing CSS variables and design system
- Must work with existing backend API endpoints (`POST /users/{user_id}/activities`)
- Must use vanilla JavaScript (no framework dependencies for MVP)
- Must follow existing code patterns and structure
- Must maintain compatibility with existing bingo card display
- Must use existing user ID handling (hardcoded for now: `gym_bro_001`)
- Must handle CORS if API is on different domain
- Must work with existing FastAPI backend response format

---

## 6. Proposed Solution

### 6.1 Solution Overview

The solution adds a new "Activity Submission" section to the home page, positioned below the bingo card. The section includes:
1. **Activity Submission Form:** Text area for description, word counter, submit button
2. **Loading State:** Visual indicator during API call
3. **Feedback Display Area:** Shows results after submission (completed tasks, points, clues)
4. **Error Handling:** Clear error messages for various failure scenarios

The implementation uses vanilla JavaScript to:
- Handle form submission
- Make API calls to backend
- Update DOM with feedback
- Update bingo card display dynamically
- Handle errors and edge cases

The design follows existing CSS patterns and integrates seamlessly with the current bingo card UI.

### 6.2 Key Features

- **Feature 1: Activity Submission Form**
  - Large text area (min 4 rows) for activity description
  - Word counter display (current / max words)
  - Submit button with loading state
  - Form validation (client-side)
  - Clear visual separation from bingo card

- **Feature 2: Real-time Feedback Display**
  - Success message with completed tasks count
  - Points earned display (prominent)
  - List of completed tasks with descriptions
  - Precise clues for close matches
  - Verification results for all tasks (organized display)

- **Feature 3: Dynamic Bingo Card Updates**
  - Automatically refresh bingo card after successful submission
  - Mark completed tasks visually
  - Update total points display
  - Smooth visual transitions

- **Feature 4: Error Handling & Validation**
  - Client-side validation (word count, empty check)
  - Network error handling
  - API error handling (400, 404, 500 responses)
  - User-friendly error messages
  - Form state preservation on errors

### 6.3 User Experience Flow

1. **Page Load:**
   ```
   User visits home page → 
   Bingo card loads → 
   Activity submission section visible below card → 
   Form is ready for input
   ```

2. **Activity Submission:**
   ```
   User types activity description → 
   Word counter updates in real-time (on input event) → 
   User clicks "Submit Activity" → 
   Form validates input → 
   Previous feedback/errors cleared → 
   Submit button disabled, loading indicator shown (replaces button text) → 
   API call made to backend → 
   Response received → 
   Feedback displayed (only relevant tasks: completed + close matches) → 
   Bingo card automatically updated (loadBingoCard called) → 
   Form cleared (textarea + feedback area) → 
   Submit button re-enabled
   ```

3. **Error Handling:**
   ```
   User submits → 
   Error occurs (validation or API) → 
   Error message displayed → 
   Form remains filled (for retry) → 
   User can correct and resubmit
   ```

### 6.4 Technical Approach

**HTML Structure:**
- New section element with class `activity-submission` below bingo card
- Form with textarea, word counter, submit button
- Feedback display area (initially hidden)
- Error message area (initially hidden)

**CSS Styling:**
- Use existing CSS variables for consistency
- Responsive design (flexbox/grid)
- Loading spinner animation
- Smooth transitions for feedback display
- Mobile-first approach

**JavaScript Implementation:**
- **Code Organization:** Add activity submission functionality to existing `bingo.js` file to keep related features together. Alternatively, create separate `activity-submission.js` file if code organization requires separation.
- Functions for:
  - Form submission handling
  - API call to backend
  - Word count calculation (updates on input event)
  - Feedback display rendering
  - Bingo card update (calls existing `loadBingoCard()`)
  - Error handling
- Event listeners for form submit, input changes (for word counter)

**Integration Points:**
- Uses existing `HARDCODED_USER_ID` constant
- Calls existing `POST /users/{user_id}/activities` endpoint
- Updates existing bingo card display functions
- Uses existing `loadBingoCard()` function to refresh card

---

## 7. Design & User Interface

### 7.1 Design Principles
- **Clarity:** Feedback messages are clear and easy to understand
- **Immediacy:** Users see results instantly after submission
- **Consistency:** Matches existing bingo card design language
- **Responsiveness:** Works seamlessly on all device sizes

### 7.2 UI/UX Requirements

**Activity Submission Section Layout:**
- Positioned below bingo card with clear visual separation
- Card-style container (matches bingo card styling)
- Section heading: "Submit Activity" or "Log Your Workout"
- Form elements arranged vertically:
  1. Label: "Activity Description"
  2. Text area (multi-line, resizable, min 4 rows)
  3. Word counter (below text area, right-aligned)
  4. Submit button (full width on mobile, auto width on desktop)
  5. Loading indicator (replaces or overlays button during submission)

**Feedback Display:**
- Success state: Green background or border, checkmark icon
- Error state: Red background or border, error icon
- Information layout:
  - Main message (prominent, large text)
  - Points earned (bold, highlighted)
  - Completed tasks list (bulleted or numbered) - shows all completed tasks
  - Precise clues section (if applicable, distinct styling) - shows all tasks with close matches
  - Summary message if no tasks completed
- **Behavior:** Feedback area is cleared when a new submission starts. After submission completes, only the most recent feedback is displayed. Error messages replace success messages and vice versa - only one message type is shown at a time.

**Visual Design:**
- Use existing color scheme (primary blue, success green, error red)
- Consistent spacing and typography
- Clear visual hierarchy (heading > form > feedback)
- Adequate whitespace for readability
- Icons for visual cues (checkmark, error, loading spinner)

**Mobile Considerations:**
- Full-width form elements on mobile
- Larger touch targets (min 44x44px)
- Adequate spacing between interactive elements
- Readable font sizes (min 16px for inputs to prevent zoom)
- Stacked layout (vertical arrangement)

### 7.3 Mockups/Wireframes

**Desktop Layout:**
```
┌─────────────────────────────────────┐
│  Hidden Gym Bingo (Header)          │
└─────────────────────────────────────┘
┌─────────────────────────────────────┐
│  Your Bingo Card                    │
│  [Bingo Grid - 4 squares]           │
│  Total Points: 20                    │
└─────────────────────────────────────┘
┌─────────────────────────────────────┐
│  Submit Activity                    │
│  ┌───────────────────────────────┐  │
│  │ Activity Description          │  │
│  │ [Text Area - 4+ rows]         │  │
│  │                               │  │
│  └───────────────────────────────┘  │
│  Word count: 45 / 300 words          │
│  [Submit Activity Button]            │
│                                      │
│  [Feedback Area - shown after submit]│
│  ✓ Great! You completed 1 task     │
│    and earned 10 points!            │
│  Completed Tasks:                    │
│  • Run 5km without breaks            │
└─────────────────────────────────────┘
```

**Mobile Layout:**
```
┌──────────────┐
│ Header       │
├──────────────┤
│ Bingo Card   │
│ [2x2 Grid]   │
│ Points: 20   │
├──────────────┤
│ Submit       │
│ Activity     │
│              │
│ [Text Area]  │
│              │
│ 45/300 words │
│              │
│ [Submit Btn] │
│              │
│ [Feedback]   │
└──────────────┘
```

---

## 8. Data & API Requirements

### 8.1 Data Model

**Frontend Data Structures:**

```javascript
// Activity submission request
{
  description: string  // User input, max 300 words
}

// Activity submission response (from backend)
{
  activity_id: string,
  user_id: string,
  description: string,
  activity_date: string,  // ISO datetime string
  submitted_at: string,   // ISO datetime string
  completed_tasks: number[],  // Array of square_ids
  points_earned: number,
  verification_results: [
    {
      square_id: number,
      task: string,
      is_completed: boolean,
      feedback: string,
      precise_clue: string | null
    }
  ]
}
```

**Frontend State Management:**
- Form state: description text, word count, submission status
- Loading state: boolean (is submitting)
- Feedback state: response data or error message
- Validation state: errors array

### 8.2 API Requirements

**Endpoint Used:**
- `POST /api/users/{user_id}/activities`
  - Request body: `{ "description": "..." }`
  - Response: ActivitySubmission object (see above)
  - Error responses: 400 (validation), 404 (user/card not found), 500 (server error)

**API Integration:**
- Use `fetch()` API for HTTP requests
- Handle CORS if needed
- Set appropriate headers (Content-Type: application/json)
- Handle response parsing (JSON)
- Handle network errors (timeout, connection failure)

### 8.3 Data Migration
- No data migration required (new feature)
- No changes to existing data structures

---

## 9. Edge Cases & Error Handling

### 9.1 Edge Cases

1. **User submits activity while another submission is in progress**
   - **Handling:** Disable submit button and form during submission, prevent duplicate API calls

2. **User types very long description (approaching 300 words)**
   - **Handling:** Show warning at 250 words, prevent submission at 300+ words, update counter in real-time

3. **Network is slow, user waits for response**
   - **Handling:** Show loading indicator, set timeout (10 seconds), show error if timeout exceeded

4. **User submits, receives response, but bingo card update fails**
   - **Handling:** Show success message for submission, log error for bingo card update, allow manual refresh

5. **User has no bingo card for current month**
   - **Handling:** Show error message: "No bingo card found. Please generate a bingo card first." with link/button to generate card

6. **User submits same activity description multiple times**
   - **Handling:** Allow it (backend handles idempotency), show feedback for each submission

7. **Response contains multiple completed tasks and multiple precise clues**
   - **Handling:** Display all clearly, organize by type (completed vs. close matches), use visual separation

8. **User navigates away during submission**
   - **Handling:** Cancel API request if possible, or let it complete in background (browser handles)

9. **Browser doesn't support fetch API (very old browsers)**
   - **Handling:** Show message to use modern browser, or provide polyfill

10. **User submits activity with special characters or emojis**
    - **Handling:** Allow it (backend handles sanitization), display properly in feedback

### 9.2 Error Scenarios

1. **Empty description submitted**
   - **User Message:** "Please enter an activity description."
   - **Recovery:** Highlight text area, focus on it, prevent submission

2. **Description exceeds 300 words**
   - **User Message:** "Activity description must be 300 words or less. You have 305 words. Please shorten your description."
   - **Recovery:** Show word count in error, allow user to edit

3. **Network error (no connection)**
   - **User Message:** "Unable to submit activity. Please check your internet connection and try again."
   - **Recovery:** Keep form data, allow retry

4. **API returns 400 (validation error)**
   - **User Message:** Display backend error message (e.g., "Activity description cannot be empty.")
   - **Recovery:** Allow user to correct and resubmit

5. **API returns 404 (user not found or no bingo card)**
   - **User Message:** "No bingo card found for current month. Please generate a bingo card first."
   - **Recovery:** Provide link or instructions to generate card

6. **API returns 500 (server error)**
   - **User Message:** "Activity submission failed. Please try again later."
   - **Recovery:** Keep form data, allow retry after delay

7. **API timeout (10+ seconds)**
   - **User Message:** "Submission is taking longer than expected. Please try again."
   - **Recovery:** Cancel request, allow retry

8. **Invalid JSON response from API**
   - **User Message:** "Received an unexpected response. Please try again."
   - **Recovery:** Log error, allow retry

### 9.3 Validation Rules

**Client-Side Validation:**
- Description must not be empty (after trimming whitespace)
- Description must not exceed 300 words
- Word count calculated by splitting on whitespace
- Validation occurs on submit (not real-time, except word counter display)
- Show validation errors immediately when submit is clicked

**Display Rules:**
- Word counter updates in real-time as user types (on input event)
- Show warning style when approaching limit (e.g., > 250 words) - visual indicator like color change
- Disable submit button if validation fails (empty or exceeds word limit)
- Show error messages in error area, replacing any existing feedback
- Error messages are displayed near the form (in errorArea div) and are cleared when a new submission starts

---

## 10. Dependencies & Risks

### 10.1 Dependencies

**Internal:**
- Backend API endpoint `POST /users/{user_id}/activities` must be implemented and working
- Existing bingo card display and update functions
- Existing CSS design system and variables
- Existing JavaScript structure and patterns

**External:**
- Modern browser with fetch API support (or polyfill)
- Network connectivity for API calls
- Backend server availability

**Technical:**
- HTML5 form elements
- CSS3 for styling and animations
- Vanilla JavaScript (ES6+)
- Fetch API for HTTP requests

### 10.2 Risks & Mitigation

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| Backend API not ready or changes | High | Low | Coordinate with backend team, use mock data for development, version API contracts |
| Poor mobile experience | High | Medium | Test on real devices, use responsive design patterns, mobile-first approach |
| Performance issues with large responses | Medium | Low | Optimize DOM updates, use efficient rendering, paginate if needed |
| Browser compatibility issues | Medium | Low | Test on target browsers, use polyfills if needed, graceful degradation |
| User confusion with feedback display | High | Medium | User testing, clear messaging, iterative design improvements |
| Network reliability affecting UX | Medium | Medium | Handle errors gracefully, show clear messages, allow retries |

---

## 11. Implementation Plan

### 11.1 Phases/Milestones

- **Phase 1: HTML Structure & Basic Styling (Day 1)**
  - Add activity submission section to HTML
  - Create form structure (textarea, counter, button)
  - Apply basic CSS styling
  - Ensure responsive layout
  - Description: Establish visual structure and layout

- **Phase 2: JavaScript Functionality (Day 2)**
  - Implement word count calculation and display
  - Implement form submission handler
  - Implement API call function
  - Add loading state management
  - Description: Core functionality for form interaction

- **Phase 3: Feedback Display (Day 3)**
  - Create feedback display area structure
  - Implement feedback rendering function
  - Handle success responses (completed tasks, points)
  - Handle precise clues display
  - Description: User feedback and results display

- **Phase 4: Error Handling & Validation (Day 4)**
  - Implement client-side validation
  - Add error message display
  - Handle API errors (400, 404, 500)
  - Handle network errors
  - Description: Robust error handling and user guidance

- **Phase 5: Bingo Card Integration (Day 5)**
  - Implement bingo card refresh after submission
  - Update completed tasks visually
  - Update total points display
  - Test integration with existing bingo card code
  - Description: Seamless integration with existing features

- **Phase 6: Testing & Refinement (Day 6-7)**
  - Test all use cases
  - Test error scenarios
  - Test mobile responsiveness
  - Fix bugs and refine UX
  - Description: Comprehensive testing and polish

### 11.2 Timeline
- **Start Date:** 2026-01-23
- **Target Completion:** 2026-01-30 (1 week)
- **Key Milestones:**
  - Day 2: Form functionality complete
  - Day 4: Error handling complete
  - Day 5: Integration complete
  - Day 7: Testing complete, ready for review

### 11.3 Resource Requirements
- **Team:** 1 frontend developer
- **Budget:** Development time only (no additional costs)
- **Infrastructure:** Existing frontend hosting sufficient

---

## 12. Testing Strategy

### 12.1 Testing Approach

**Unit Testing:**
- Test word count calculation function
- Test form validation logic
- Test feedback rendering function
- Test error message formatting

**Integration Testing:**
- Test form submission with mock API responses
- Test API integration with real backend (development environment)
- Test bingo card update after submission
- Test error handling with various API responses

**End-to-End Testing:**
- Test complete flow: type description → submit → see feedback → see bingo card update
- Test error scenarios end-to-end
- Test mobile experience on real devices

**User Acceptance Testing (UAT):**
- Test with real users (internal team)
- Gather feedback on UX and clarity
- Test on various devices and browsers
- Verify all use cases work as expected

### 12.2 Test Scenarios

1. **Submit activity that completes one task**
   - Input: "I ran 5km today"
   - Expected: Success message, 1 task completed, 10 points, bingo card updated

2. **Submit activity that completes multiple tasks**
   - Input: "I did 3 sets of 10 pull-ups and ran 5km"
   - Expected: Success message, multiple tasks listed, points summed, bingo card updated

3. **Submit activity with close match**
   - Input: "I ran 4km today"
   - Expected: Activity logged message, precise clue displayed, no tasks completed

4. **Submit empty description**
   - Input: "" or whitespace only
   - Expected: Validation error, form not submitted

5. **Submit description exceeding 300 words**
   - Input: Very long text (305 words)
   - Expected: Validation error, submission prevented

6. **Network error during submission**
   - Simulate: Disconnect network, submit form
   - Expected: Error message, form data preserved, can retry

7. **API returns 404 (no bingo card)**
   - Simulate: User without bingo card
   - Expected: Clear error message with guidance

8. **Submit activity when bingo card is from previous month**
   - Simulate: User has bingo card for previous month but not current month
   - Expected: 404 error with message to generate current month's bingo card

9. **Mobile device testing**
   - Test: Submit activity on mobile device (320px width)
   - Expected: Form is usable, buttons are touch-friendly, layout is readable

10. **Rapid multiple submissions**
    - Test: Submit multiple activities quickly
    - Expected: Each submission processes correctly, no race conditions

### 12.3 Performance Testing

**Load Testing:**
- Test form responsiveness during typing (word count updates)
- Test API call performance (should be < 2 seconds for mocked service)
- Test DOM update performance after response

**Responsiveness Testing:**
- Test on slow network connections (3G simulation)
- Test with large response payloads (multiple completed tasks)
- Test form interactions feel instant

---

## 13. Launch & Rollout Plan

### 13.1 Launch Strategy
- **Approach:** Direct launch to all users (feature is ready when backend is ready)
- **Target Users:** All existing users of Hidden Gym Bingo application
- **Communication:** Feature is available immediately when deployed (no separate announcement needed, part of activity submission feature launch)

### 13.2 Rollout Phases
- **Phase 1:** Deploy to development environment, internal testing
- **Phase 2:** Deploy to production when backend is ready
- **Phase 3:** Monitor for issues, gather user feedback

### 13.3 Rollback Plan
- **Conditions for Rollback:**
  - Critical bugs affecting form submission
  - Security vulnerabilities
  - Performance issues causing page slowdown
- **Rollback Procedure:**
  1. Revert frontend code changes
  2. Deploy previous version
  3. Verify site functionality restored
  4. Investigate and fix issues
  5. Redeploy when ready

---

## 14. Monitoring & Analytics

### 14.1 Key Metrics to Track

- **Form Usage Rate:** Percentage of users who use the activity submission form
  - Target: 70%+ of active users submit at least one activity per week
  - Measurement: Track form submissions, compare to active user count

- **Form Completion Rate:** Percentage of users who start filling form and complete submission
  - Target: 90%+
  - Measurement: Form starts vs. successful submissions

- **Average Submission Time:** Time from page load to successful submission
  - Target: < 30 seconds
  - Measurement: Track time from form focus to submission success

- **Error Rate:** Percentage of submissions that result in user-facing errors
  - Target: < 5%
  - Measurement: Count error displays vs. total submissions

- **Mobile Usage:** Percentage of submissions from mobile devices
  - Target: Track for future mobile optimization
  - Measurement: User agent detection or screen width tracking

### 14.2 Monitoring & Alerts

**What to Monitor:**
- JavaScript errors in browser console
- API call failure rates
- Form submission success rates
- User-reported issues or confusion

**Alert Thresholds:**
- JavaScript error rate > 1%: Warning
- API failure rate > 10%: Critical alert
- Form completion rate < 80%: Warning (investigate UX issues)

### 14.3 Post-Launch Analysis

**Evaluation Method:**
- Weekly review of usage metrics
- User feedback collection (in-app or surveys)
- Analysis of error patterns
- Review of user behavior (time to submit, retry rates)

**Review Cadence:**
- Daily monitoring for first week
- Weekly reviews for first month
- Monthly reviews thereafter

**Success Criteria Review:**
- After 1 week: Review adoption rates and initial feedback
- After 1 month: Comprehensive analysis of all metrics
- Adjust features and UX based on findings

---

## 15. Open Questions & Decisions Needed

- **Q1:** Should the activity submission section be collapsible/expandable to save screen space?
  - **Decision Needed From:** Product Owner / UX Team
  - **Impact:** Affects page layout and user experience

- **Q2:** Should we show activity history in the same section or separate page?
  - **Decision Needed From:** Product Owner
  - **Current Assumption:** Separate feature, not in MVP scope
  - **Impact:** Affects information architecture

- **Q3:** Should we auto-scroll to feedback after submission, or keep current scroll position?
  - **Decision Needed From:** UX Team
  - **Impact:** User experience and page behavior

- **Q4:** Should we show a "Recent Activities" summary in the submission section?
  - **Decision Needed From:** Product Owner
  - **Impact:** Additional UI complexity, but may increase engagement

- **Q5:** Should we implement draft saving (localStorage) for activity descriptions?
  - **Decision Needed From:** Product Owner
  - **Current Assumption:** Not in MVP scope
  - **Impact:** Additional development time, but improves UX

---

## 16. Alternatives Considered

### 16.1 Alternative 1: Separate Activity Submission Page
- **Description:** Create a dedicated page for activity submission, separate from home page
- **Pros:** More screen space, focused experience, easier to add more features later
- **Cons:** Requires navigation, breaks flow, users may forget to submit
- **Why Not Chosen:** User requested section on home page, better for quick submissions, keeps everything in one place

### 16.2 Alternative 2: Modal/Dialog for Activity Submission
- **Description:** Show activity submission form in a modal overlay when button is clicked
- **Pros:** Doesn't take up permanent screen space, focused interaction
- **Cons:** May feel disconnected, harder to see feedback alongside bingo card
- **Why Not Chosen:** User requested section on home page, inline feedback is better UX

### 16.3 Alternative 3: Inline Editing Within Bingo Card
- **Description:** Allow users to click on bingo squares to submit activities for that specific task
- **Pros:** Very contextual, clear task association
- **Cons:** Doesn't support activities that complete multiple tasks, more complex UX
- **Why Not Chosen:** Backend checks all tasks, not just one, so separate form is more appropriate

### 16.4 Alternative 4: Use a Frontend Framework (React, Vue, etc.)
- **Description:** Build feature using a modern frontend framework
- **Pros:** Better state management, component reusability, modern development patterns
- **Cons:** Adds dependency, requires learning curve, overkill for simple form
- **Why Not Chosen:** Current codebase uses vanilla JavaScript, keep it simple for MVP, can migrate later if needed

---

## 17. Appendices

### 17.1 Glossary

- **Activity Submission Section:** The UI component on the home page for submitting activities
- **Feedback Display:** The area that shows results after activity submission (completed tasks, points, clues)
- **Precise Clue:** Specific hint shown when an activity is close to completing a task but doesn't fully meet requirements
- **Word Counter:** Real-time display showing current word count and maximum allowed (300 words)
- **Loading State:** Visual indicator (spinner, progress bar) shown during API call
- **Verification Results:** Complete feedback from backend about how activity matched all tasks in bingo card

### 17.2 References

- Backend PRD: `activity_submission_prd.md` - Backend activity submission feature specification
- Frontend Code: `frontend/index.html`, `frontend/js/bingo.js`, `frontend/css/style.css`
- Backend API: `backend/app/api/endpoints/activities.py`
- Design System: Existing CSS variables and styling patterns

### 17.3 Change Log

| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2026-01-23 | 1.0 | Development Team | Initial draft |
| 2026-01-23 | 1.1 | Development Team | Clarified feedback display scope, loading indicator behavior, word counter updates, graceful degradation, feedback persistence, error handling, added escapeHtml function, updated code examples |

---

## Implementation Notes for Developers

### HTML Structure

Add the following section to `index.html` after the bingo card container:

```html
<div class="activity-submission-container">
    <h2>Submit Activity</h2>
    <form id="activitySubmissionForm">
        <label for="activityDescription">Activity Description</label>
        <textarea 
            id="activityDescription" 
            name="description" 
            rows="4" 
            placeholder="Describe your workout activity (e.g., 'I ran 5km today')"
            required
        ></textarea>
        <!-- Note: No maxlength attribute - word validation (300 words) is enforced on submit, not character limit -->
        <div class="word-counter">
            <span id="wordCount">0</span> / 300 words
        </div>
        <button type="submit" id="submitActivityBtn">Submit Activity</button>
    </form>
    <div id="feedbackArea" class="feedback-area" style="display: none;">
        <!-- Feedback will be inserted here -->
    </div>
    <div id="errorArea" class="error-area" style="display: none;">
        <!-- Errors will be inserted here -->
    </div>
</div>
```

### JavaScript Implementation Structure

```javascript
// Constants
const HARDCODED_USER_ID = "gym_bro_001";
const MAX_WORDS = 300;
const API_ENDPOINT = `/api/users/${HARDCODED_USER_ID}/activities`;

// Functions needed:
// 1. calculateWordCount(text) -> number
// 2. updateWordCounter() -> void (updates on input event)
// 3. validateForm() -> boolean
// 4. handleFormSubmit(event) -> void
// 5. submitActivity(description) -> Promise<ActivitySubmission>
// 6. displayFeedback(response) -> void (clears errors, shows only relevant tasks)
// 7. displayError(error) -> void (clears feedback, shows error)
// 8. updateBingoCard() -> void (calls existing loadBingoCard())
// 9. clearForm() -> void (clears textarea and feedback/error areas)
// 10. escapeHtml(text) -> string (XSS prevention)
```

### CSS Styling Guidelines

- Use existing CSS variables for colors
- Match bingo card container styling (card background, border-radius, padding)
- Ensure adequate spacing between form elements
- Make feedback area visually distinct (success: green, error: red)
- Ensure mobile responsiveness (stack elements vertically, full width)

### API Integration Example

```javascript
async function submitActivity(description) {
    try {
        const response = await fetch(API_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ description }),
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Submission failed');
        }
        
        return await response.json();
    } catch (error) {
        throw error;
    }
}
```

### Error Handling Pattern

```javascript
function displayError(message) {
    // Clear any existing feedback first
    const feedbackArea = document.getElementById('feedbackArea');
    feedbackArea.style.display = 'none';
    feedbackArea.innerHTML = '';
    
    // Show error message
    const errorArea = document.getElementById('errorArea');
    errorArea.style.display = 'block';
    errorArea.innerHTML = `
        <div class="error-message">
            <strong>Error:</strong> ${escapeHtml(message)}
        </div>
    `;
    // Scroll to error
    errorArea.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
```

### Feedback Display Pattern

```javascript
function displayFeedback(response) {
    // Clear any existing error messages first
    const errorArea = document.getElementById('errorArea');
    errorArea.style.display = 'none';
    errorArea.innerHTML = '';
    
    // Show feedback
    const feedbackArea = document.getElementById('feedbackArea');
    feedbackArea.style.display = 'block';
    
    let html = '<div class="feedback-success">';
    html += `<h3>✓ Activity Submitted!</h3>`;
    
    if (response.completed_tasks.length > 0) {
        html += `<p><strong>You completed ${response.completed_tasks.length} task(s) and earned ${response.points_earned} points!</strong></p>`;
        html += '<ul>';
        // Show only completed tasks (relevant results)
        response.verification_results
            .filter(r => r.is_completed)
            .forEach(result => {
                html += `<li>${escapeHtml(result.task)}</li>`;
            });
        html += '</ul>';
    } else {
        html += '<p>Activity logged! Your activity didn\'t complete any tasks this time, but keep trying!</p>';
    }
    
    // Show precise clues if any (relevant results - close matches)
    const closeMatches = response.verification_results.filter(r => r.precise_clue);
    if (closeMatches.length > 0) {
        html += '<div class="precise-clues"><h4>You\'re close!</h4><ul>';
        closeMatches.forEach(result => {
            html += `<li>${escapeHtml(result.precise_clue)}</li>`;
        });
        html += '</ul></div>';
    }
    
    html += '</div>';
    feedbackArea.innerHTML = html;
    
    // Scroll to feedback
    feedbackArea.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
```

### Security Considerations

- Always escape HTML when displaying user input or API responses
- Validate input client-side but never trust it (backend validates too)
- Use `textContent` or proper escaping functions to prevent XSS
- Sanitize any data before inserting into DOM

**HTML Escaping Function:**

```javascript
function escapeHtml(text) {
    if (text == null) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
```

Use this function when inserting user input or API response data into the DOM via `innerHTML` to prevent XSS attacks.
