# Product Requirements Document: Activity Submission Feature Improvements

## Document Metadata
- **Title:** Activity Submission Feature Improvements - Response Display and Interactive Q&A
- **Author:** Development Team
- **Date:** 2026-01-23
- **Status:** Draft
- **Version:** 1.0
- **Stakeholders:** Development Team, Product Owner
- **Related Documents:** 
  - `activity_submission_prd.md` (Backend Activity Submission Feature)
  - `frontend_activity_submission_prd.md` (Frontend Activity Submission Feature)
  - `ai_verification_service_prd.md` (AI Verification Service)

---

## 1. Executive Summary

This PRD describes improvements to the activity submission feature that enhance user experience through better feedback display and interactive Q&A during task verification. The improvements include: (1) ensuring the activity submission view clearly displays the complete response from the activity submission endpoint, and (2) implementing an interactive Q&A flow where the AITaskVerificationService gathers all clarifying questions for all tasks needing clarification, then asks them one by one in a unified chat interface positioned next to the submission text box. When Q&A is needed, users must answer all questions before the activity submission can be completed - there is no option to skip Q&A.

**Key Metrics:**
- Q&A engagement rate: 30%+ of verifications trigger Q&A when needed
- Q&A completion rate: 80%+ of users complete Q&A sessions when started
- Verification accuracy improvement: 10%+ increase in accurate task completion detection
- User satisfaction: >85% of users find Q&A helpful when used
- Response display clarity: 100% of submissions show complete endpoint response

---

## 2. Problem Statement

### 2.1 Current State

**Response Display:**
- Activity submission endpoint returns comprehensive verification results
- Frontend displays feedback but may not show all response details clearly
- Users may not see the complete verification response structure

**Task Verification Limitations:**
- Current verification is a single-pass process: activity description → verification result
- No mechanism for the AI to ask clarifying questions when activity descriptions are ambiguous
- Examples of ambiguity:
  - User submits "ran 5km" but task requires "Run 5km without breaks" - AI cannot verify if breaks occurred
  - User submits "did pull-ups" but task requires "3 sets of 10 pull-ups" - AI cannot verify exact count
  - User submits vague descriptions that need clarification to verify accurately

### 2.2 User Impact

**Affected Users:**
- All users submitting activities for task verification
- Users whose activities are ambiguous or lack sufficient detail
- Users who receive "not completed" results due to missing information rather than actual non-compliance

**Impact Severity:**
- **High**: Users may have valid activities rejected due to insufficient information
- **Medium**: Users don't have opportunity to clarify ambiguous activities
- **Medium**: Verification accuracy suffers when activities are incomplete or vague

### 2.3 Business Impact

**Current Problems:**
- Lower verification accuracy for ambiguous activity descriptions
- User frustration when valid activities are incorrectly marked incomplete
- No way to gather additional context when needed
- Missed opportunities to help users understand task requirements

**Opportunities:**
- Improved verification accuracy through interactive clarification
- Better user experience with conversational verification
- Higher task completion rates through clarification
- Foundation for more intelligent verification workflows

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals

1. **Complete Response Display**: Ensure the activity submission view displays the complete, structured response from the activity submission endpoint in a clear, organized manner
2. **Interactive Q&A**: Implement optional Q&A flow where AITaskVerificationService can ask clarifying questions for each task when needed
3. **Improved Accuracy**: Increase verification accuracy by allowing users to provide additional context through Q&A
4. **User-Friendly Interface**: Create intuitive chat-like interface for Q&A interactions
5. **Flexible Flow**: Support Q&A for multiple tasks simultaneously, with independent conversation threads per task

### 3.2 Success Metrics

**Primary Metrics:**
- **Response Display Completeness**: 100% of submissions display complete endpoint response
  - Measurement: Manual verification that all response fields are displayed
  - Target: All response fields visible and organized clearly
- **Q&A Engagement Rate**: 30%+ of verifications trigger Q&A when needed
  - Measurement: Percentage of verifications where AI requests additional questions
  - Target: 30%+ of verifications with ambiguous activities trigger Q&A
- **Q&A Completion Rate**: 80%+ of users complete Q&A sessions when started
  - Measurement: Percentage of Q&A sessions that complete (user answers all questions or AI finishes)
  - Target: 80%+ completion rate
- **Verification Accuracy Improvement**: 10%+ increase in accurate task completion detection
  - Measurement: Compare accuracy before/after Q&A implementation
  - Target: 10%+ improvement in verification accuracy

**Secondary Metrics:**
- **User Satisfaction**: >85% of users find Q&A helpful when used
  - Measurement: User feedback surveys
  - Target: 85%+ positive feedback on Q&A feature
- **Average Q&A Questions per Task**: 2-3 questions on average
  - Measurement: Track number of questions asked per Q&A session
  - Target: Average 2-3 questions per task requiring Q&A
- **Q&A Response Time**: <3 seconds per question/answer round
  - Measurement: Time from user answer submission to next question or completion
  - Target: P95 response time <3 seconds

### 3.3 Non-Goals

- Q&A for mocked verification service (only for AI verification)
- Asynchronous Q&A (all Q&A happens synchronously during submission)
- Q&A history persistence beyond activity submission (Q&A is part of verification, not separate)
- Multi-language Q&A support in initial version
- Voice input for Q&A responses
- Q&A for activities that clearly don't match any tasks
- Ability to skip Q&A questions (all questions must be answered to complete submission)

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas

- **Active Gym User:** Submits activities regularly, wants accurate verification and clear feedback
- **Casual Fitness Enthusiast:** May submit vague descriptions, needs clarification opportunities
- **Detail-Oriented User:** Wants to see complete verification results and understand all feedback

### 4.2 User Stories

- As a user, I want to see the complete response from the activity submission endpoint so that I understand all verification details
- As a user, I want the AI to ask me clarifying questions when my activity description is ambiguous so that I can provide more context
- As a user, I want to answer questions about my activity so that the verification can be more accurate
- As a user, I want to see a clear chat interface for Q&A so that the interaction feels natural
- As a user, I want to see which task each question relates to so that I can provide relevant answers
- As a user, I want to understand that answering Q&A questions is required to complete my activity submission

### 4.3 Key Use Cases

1. **Use Case 1: Complete Response Display**
   - Scenario: User submits activity and wants to see all verification details
   - Steps:
     1. User submits activity description
     2. System processes verification
     3. System displays complete response including:
        - All verification results for all tasks
        - Completed tasks list
        - Points earned
        - Precise clues for close matches
        - All feedback messages
   - Expected Outcome: User sees comprehensive verification results in organized format

2. **Use Case 2: Q&A for Ambiguous Activity - Single Task**
   - Scenario: User submits "ran 5km" but task requires "Run 5km without breaks"
   - Steps:
     1. User submits: "I ran 5km today"
     2. System performs initial verification
     3. AI determines task "Run 5km without breaks" needs clarification
     4. AI gathers initial question: "Was this run completed without any breaks?"
     5. System displays optional Q&A chat interface next to submission text box
     6. AI asks question in chat: "For 'Run 5km without breaks': Was this run completed without any breaks?"
     7. User responds in chat: "Yes, I ran continuously without stopping"
     8. AI processes answer and determines sufficient information received
     9. System completes verification with Q&A context
     10. System displays final verification results (task marked as completed)
   - Expected Outcome: Task is correctly verified as completed after clarification, with Q&A happening in unified chat interface

3. **Use Case 3: Q&A for Multiple Tasks**
   - Scenario: User submits activity that matches multiple tasks, some need clarification
   - Steps:
     1. User submits: "I did pull-ups and ran"
     2. System performs initial verification
     3. AI identifies all tasks needing clarification and gathers all initial questions:
        - Task 1: "Complete 3 sets of 10 pull-ups" - Question: "How many sets of pull-ups did you complete?"
        - Task 2: "Run 5km without breaks" - Question: "How far did you run?"
     4. System displays optional Q&A chat interface next to submission text box
     5. System asks first question: "How many sets of pull-ups did you complete?" (for Task 1)
     6. User answers: "3 sets"
     7. System asks next question: "How far did you run?" (for Task 2)
     8. User answers: "5km"
     9. System asks follow-up: "Was your run completed without any breaks?" (for Task 2)
     10. User answers: "Yes, continuous"
     11. System processes all answers and completes verification
     12. System shows final verification results
   - Expected Outcome: All tasks are verified accurately after Q&A, with questions asked sequentially in a single chat interface

4. **Use Case 4: User Doesn't Answer Q&A Questions**
   - Scenario: User doesn't answer clarifying questions within timeout period
   - Steps:
     1. User submits activity
     2. System gathers all initial questions for tasks needing clarification
     3. System displays Q&A chat interface
     4. System asks first question
     5. User doesn't respond within 30 seconds (timeout)
     6. System cancels activity submission
     7. System shows message: "Activity submission cancelled. Please answer all questions to complete submission."
     8. Activity is not saved, user can start over
   - Expected Outcome: Activity submission is cancelled, no activity is saved, user must answer all questions to complete submission

5. **Use Case 5: Q&A Determines Task Not Completed**
   - Scenario: User's answers reveal task requirements not met
   - Steps:
     1. User submits: "I ran today"
     2. AI asks: "How far did you run?"
     3. User responds: "3km"
     4. AI asks: "Was it without breaks?"
     5. User responds: "I took a 2-minute break at 2km"
     6. AI determines task "Run 5km without breaks" is not completed
     7. AI provides precise clue: "You ran 3km with a break. The task requires running 5km continuously without breaks."
     8. System shows verification result with helpful feedback
   - Expected Outcome: User understands why task wasn't completed and what's needed

---

## 5. Requirements

### 5.1 Functional Requirements

**Response Display Requirements:**
- **FR-1:** System must display the complete response object returned from `POST /users/{user_id}/activities` endpoint
- **FR-2:** System must show all fields from the response:
  - `activity_id`
  - `user_id`
  - `description`
  - `activity_date`
  - `submitted_at`
  - `completed_tasks` (array of square_ids)
  - `points_earned`
  - `verification_results` (complete array with all tasks)
- **FR-3:** System must organize verification results clearly:
  - Completed tasks section (all tasks with `is_completed: true`)
  - Close matches section (all tasks with `precise_clue` but not completed)
  - Other tasks section (tasks with no match)
- **FR-4:** System must display verification results in a structured, readable format
- **FR-5:** System must show all feedback messages and precise clues from verification results

**Interactive Q&A Requirements:**
- **FR-6:** AITaskVerificationService must be able to request Q&A for tasks when activity description is ambiguous
- **FR-7:** System must gather all initial questions for all tasks needing clarification before starting Q&A
- **FR-8:** System must display Q&A chat interface positioned next to the activity submission text box when questions are needed
- **FR-9:** System must ask questions one by one in a single, unified chat interface (not separate per task)
- **FR-10:** System must require users to answer all questions before activity submission can be completed
- **FR-11:** System must not allow users to skip Q&A - submission cannot proceed without answering all questions
- **FR-12:** AI must be able to ask follow-up questions based on user responses (questions asked sequentially, max 5 questions per task, but total questions may exceed 5 if multiple tasks need clarification)
- **FR-13:** AI must be able to complete verification after receiving sufficient information for all tasks
- **FR-14:** System must update verification results based on all Q&A responses
- **FR-15:** System must show which task each question relates to in the chat interface
- **FR-16:** System must handle Q&A timeout (30 seconds of inactivity = cancel submission, activity not saved)
- **FR-17:** System must store complete Q&A conversation history as part of activity submission
- **FR-18:** Q&A must only be available when using AITaskVerificationService (not mocked service)
- **FR-19:** System must process Q&A synchronously during activity submission
- **FR-20:** System must show Q&A progress in chat (e.g., "Question 2 of 4" across all tasks)
- **FR-21:** System must allow user to see complete conversation history in the chat interface
- **FR-22:** System must maintain conversation context across all questions (all questions and answers visible in single chat)
- **FR-23:** System must cancel activity submission if user doesn't answer questions (no activity saved)
- **FR-24:** System must prevent activity submission from completing until all Q&A questions are answered

### 5.2 Non-Functional Requirements

**Performance:**
- Q&A question generation: <2 seconds per question
- Q&A response processing: <3 seconds per answer
- Complete Q&A session: <15 seconds for typical 2-3 question session
- Response display rendering: <500ms

**Security:**
- Q&A responses must be sanitized to prevent injection attacks
- Q&A data must be stored securely in database
- User input validation for Q&A responses (max 500 words per answer)

**Reliability:**
- Q&A system must handle AI service failures gracefully (fallback to initial verification, or cancel submission if Q&A is required)
- System must handle network errors during Q&A gracefully (allow retry or cancel submission)
- System must clearly communicate that Q&A is required for submission completion

**Usability:**
- Q&A interface must be intuitive and chat-like, positioned next to submission text box
- Clear visual indication of which task each question relates to
- Clear indication that answering all questions is required to complete submission
- Chat interface should be collapsible/expandable to save screen space
- All questions and answers visible in single scrollable conversation thread
- Clear messaging that submission cannot proceed without answering all questions

### 5.3 Technical Constraints

- Must integrate with existing FastAPI backend architecture
- Must use existing AITaskVerificationService (extend, don't replace)
- Must work with existing frontend JavaScript codebase
- Must maintain compatibility with existing activity submission endpoint
- Q&A must work only with AI verification service (not mocked)
- Must support existing MongoDB database structure
- Must follow existing domain model patterns

---

## 6. Proposed Solution

### 6.1 Solution Overview

The solution consists of three main components:

1. **Enhanced Response Display**: Improve frontend to show complete, organized verification response
2. **Q&A Service Extension**: Extend AITaskVerificationService to support interactive Q&A
3. **Q&A Frontend Interface**: Create chat-like interface for Q&A interactions

**Architecture:**
- Backend: Extend `AITaskVerificationService` with Q&A methods
- Backend: Add Q&A state management and conversation tracking
- Backend: Extend activity submission endpoint to support Q&A flow
- Frontend: Enhance response display to show all fields
- Frontend: Add Q&A chat interface component
- Frontend: Integrate Q&A into activity submission flow

### 6.2 Key Features

**Feature 1: Enhanced Response Display**
- Reorganize verification results display
- Show all response fields in structured sections
- Improve visual hierarchy and readability
- Add expandable sections for detailed information

**Feature 2: Q&A Service Extension**
- Add `request_clarification()` method to AITaskVerificationService
- Add `process_qa_response()` method to handle user answers
- Add conversation state tracking per task
- Add logic to determine when Q&A is needed

**Feature 3: Q&A Frontend Interface**
- Unified chat interface positioned next to (or below) activity submission text box
- Single conversation thread showing all questions and answers in chronological order
- Task context shown with each question (e.g., "For 'Run 5km without breaks': [question]")
- Input field for user responses at bottom of chat
- "Skip All Questions" button to skip entire Q&A session
- Progress indicator showing total questions (e.g., "Question 2 of 4")
- Scrollable conversation history displaying all messages
- Chat appears when Q&A is needed, can be collapsed/expanded

**Feature 4: Q&A Integration**
- Modify activity submission flow to support unified Q&A chat
- Gather all initial questions for all tasks before starting Q&A
- Ask questions one by one in single chat interface
- Add Q&A state management in frontend (single conversation history)
- Handle Q&A responses sequentially and update verification
- Store complete Q&A conversation history with activity submission

### 6.3 User Experience Flow

**Standard Flow (No Q&A):**
```
User submits activity → 
System verifies → 
System displays complete response → 
Done
```

**Q&A Flow:**
```
User submits activity → 
System performs initial verification → 
AI determines which tasks need Q&A → 
AI gathers all initial questions for all tasks needing clarification → 
System displays optional Q&A chat interface next to submission text box → 
AI asks first question (for Task X) → 
User answers in chat → 
AI processes answer and determines next question (may be for same task or different task) → 
AI asks next question → 
User answers → 
[Repeat until all tasks have sufficient information or max questions reached] → 
After all Q&A complete: System displays final verification results
```

### 6.4 Technical Approach

**Backend Changes:**

1. **Extend AITaskVerificationService:**
   ```python
   class AITaskVerificationService(TaskVerificationService):
       async def verify_activity_with_qa(
           self,
           activity_description: str,
           bingo_card: BingoCard,
           qa_responses: Optional[Dict[int, List[QAResponse]]] = None
       ) -> Tuple[List[TaskVerificationResult], List[QARequest]]:
           """Verify activity and return Q&A requests if needed"""
       
       async def process_qa_response(
           self,
           task_square_id: int,
           question: str,
           user_answer: str,
           conversation_history: List[QAMessage]
       ) -> Tuple[Optional[str], bool]:
           """Process user answer and return next question or completion"""
   ```

2. **New Domain Models:**
   ```python
   class QARequest(BaseModel):
       square_id: int
       task: str
       question: str
       question_number: int
       max_questions: int
   
   class QAResponse(BaseModel):
       square_id: int
       question: str
       answer: str
       timestamp: datetime
   
   class QAMessage(BaseModel):
       role: str  # "ai" or "user"
       content: str
       timestamp: datetime
   ```

3. **Extend Activity Submission Endpoint:**
   - Add optional `qa_responses` parameter to submission endpoint
   - Support multi-step Q&A flow
   - Store Q&A history in activity submission

**Frontend Changes:**

1. **Enhanced Response Display:**
   - Reorganize `displayFeedback()` function
   - Add sections for all response fields
   - Improve visual organization

2. **Q&A Interface Component:**
   - Create Q&A chat UI
   - Handle Q&A state management
   - Integrate with activity submission flow

3. **Q&A Flow Integration:**
   - Modify `handleFormSubmit()` to support Q&A
   - Add Q&A state tracking
   - Handle Q&A responses and updates

---

## 7. Design & User Interface

### 7.1 Design Principles

- **Clarity**: Complete response display shows all information clearly
- **Conversational**: Q&A interface feels natural and chat-like
- **Contextual**: Always show which task is being discussed
- **Optional**: Users can skip Q&A if desired
- **Progressive**: Q&A happens one task at a time for clarity

### 7.2 UI/UX Requirements

**Enhanced Response Display:**
- Organized sections:
  - Activity Summary (activity_id, date, description)
  - Verification Results:
    - Completed Tasks (with checkmarks)
    - Close Matches (with precise clues)
    - Other Tasks (no match)
  - Points Summary
- Expandable sections for detailed information
- Clear visual hierarchy

**Q&A Interface:**
- Chat interface positioned next to (or below) the activity submission text box
- Chat-like message bubbles in single conversation thread:
  - AI questions: Left-aligned, distinct styling, with task context (e.g., "For 'Run 5km without breaks': [question]")
  - User answers: Right-aligned, distinct styling
- Chat header: "Please answer these questions to complete your submission" or "Clarification Required"
- Input field: Text area at bottom of chat for user responses
- Action buttons:
  - "Send" or "Submit Answer" button (required to proceed)
- Progress indicator: "Question 2 of 4" (total across all tasks)
- Conversation history: Scrollable message list showing all questions and answers in chronological order
- Chat visibility: Chat appears when Q&A is needed, cannot be dismissed until all questions answered
- Required indicator: Clear visual indication that answering is required (e.g., "Required" label, disabled submit button until answered)

**Visual Design:**
- Use existing color scheme
- Chat interface matches overall app design
- Clear distinction between Q&A and main submission
- Smooth transitions between Q&A and results display

### 7.3 Mockups/Wireframes

**Enhanced Response Display:**
```
┌─────────────────────────────────────┐
│  Activity Submission Results        │
├─────────────────────────────────────┤
│  Activity ID: abc123                 │
│  Date: 2026-01-23                   │
│  Description: I ran 5km today        │
├─────────────────────────────────────┤
│  ✓ Completed Tasks (1)               │
│  • Run 5km without breaks           │
│                                     │
│  💡 Close Matches (1)                │
│  • Complete 3 sets of 10 pull-ups   │
│    Clue: You're close! You need... │
│                                     │
│  Points Earned: 10                   │
└─────────────────────────────────────┘
```

**Activity Submission with Q&A Chat:**
```
┌─────────────────────────────────────────────────────────┐
│  Submit Activity                                        │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────┐  ┌─────────────────────────┐ │
│  │ Activity Description │  │ Q&A Required             │ │
│  │ [Text area]          │  │ Please answer to complete│ │
│  │                       │  │ ┌─────────────────────┐ │ │
│  │                       │  │ │ [AI] For 'Run 5km   │ │ │
│  │                       │  │ │  without breaks':   │ │ │
│  │                       │  │ │ Was this run        │ │ │
│  │                       │  │ │ without breaks?     │ │ │
│  │                       │  │ │ (Q1 of 3) Required │ │ │
│  │                       │  │ ├─────────────────────┤ │ │
│  │                       │  │ │        [User] Yes, │ │ │
│  │                       │  │ │        continuous   │ │ │
│  │                       │  │ ├─────────────────────┤ │ │
│  │                       │  │ │ [AI] For '3 sets   │ │ │
│  │                       │  │ │  of pull-ups':     │ │ │
│  │                       │  │ │ How many sets?     │ │ │
│  │                       │  │ │ (Q2 of 3) Required│ │ │
│  │                       │  │ ├─────────────────────┤ │ │
│  │                       │  │ │ [Text input]       │ │ │
│  │                       │  │ │ [Send Answer]       │ │ │
│  │                       │  │ └─────────────────────┘ │ │
│  └─────────────────────┘  └─────────────────────────┘ │
│  [Submit Activity] - Disabled until all Q&A answered  │
└─────────────────────────────────────────────────────────┘
```

---

## 8. Data & API Requirements

### 8.1 Data Model

**New Domain Models:**

```python
class QARequest(BaseModel):
    square_id: int
    task: str
    question: str
    question_number: int
    max_questions: int = 5

class QAResponse(BaseModel):
    square_id: int
    question: str
    answer: str
    timestamp: datetime

class QAMessage(BaseModel):
    role: str  # "ai" or "user"
    content: str
    timestamp: datetime

class QASession(BaseModel):
    square_id: int
    task: str
    messages: List[QAMessage]
    is_complete: bool
    started_at: datetime
    completed_at: Optional[datetime] = None
```

**Extended Activity Submission Model:**

```python
class ActivitySubmission(BaseModel):
    # ... existing fields ...
    qa_sessions: List[QASession] = []  # New field for Q&A history
```

**Database Schema Updates:**

- Add `qa_sessions` array to `activities` collection:
  ```json
  {
    "qa_sessions": [
      {
        "square_id": 1,
        "task": "Run 5km without breaks",
        "messages": [
          {"role": "ai", "content": "...", "timestamp": "..."},
          {"role": "user", "content": "...", "timestamp": "..."}
        ],
        "is_complete": true,
        "started_at": "...",
        "completed_at": "..."
      }
    ]
  }
  ```

### 8.2 API Requirements

**Extended Endpoint: POST `/users/{user_id}/activities`**

**Request Body (with Q&A):**
```json
{
  "description": "I ran 5km today",
  "qa_responses": [
    {
      "square_id": 1,
      "question": "Was this run completed without any breaks?",
      "answer": "Yes, I ran continuously without stopping"
    },
    {
      "square_id": 2,
      "question": "How many sets of pull-ups did you complete?",
      "answer": "3 sets"
    }
  ]
}
```

**Note:** `qa_responses` is a flat array of all Q&A responses in chronological order, not grouped by task. The backend processes them and determines which tasks need more questions.

**Response (with Q&A):**
```json
{
  "activity_id": "abc123",
  "user_id": "gym_bro_001",
  "description": "I ran 5km today",
  "activity_date": "2026-01-23T00:00:00Z",
  "submitted_at": "2026-01-23T14:30:00Z",
  "completed_tasks": [1],
  "points_earned": 10,
  "verification_results": [...],
  "qa_sessions": [
    {
      "square_id": 1,
      "task": "Run 5km without breaks",
      "messages": [...],
      "is_complete": true
    }
  ],
  "qa_requests": [
    {
      "square_id": 2,
      "task": "Complete 3 sets of 10 pull-ups",
      "question": "How many sets of pull-ups did you complete?",
      "question_number": 1,
      "max_questions": 5
    }
  ]
}
```

**New Response Field: `qa_requests`**
- Array of `QARequest` objects
- Indicates which tasks need Q&A
- Returned when AI determines clarification is needed
- Empty array if no Q&A needed

**Q&A Flow:**
1. Initial submission: `POST /users/{user_id}/activities` with `description` only
2. If Q&A needed: Response includes `qa_requests` array with all initial questions for all tasks needing clarification (e.g., if 3 tasks need Q&A, array contains 3 QARequest objects)
3. User answers first question: `POST /users/{user_id}/activities` with `qa_responses` array containing the answer (single QAResponse object)
4. Backend processes answer, updates verification for that task, and determines next question (if any)
5. Response includes next question (if any) in `qa_requests` array (single QARequest object, or empty array if all Q&A complete)
6. Process continues question-by-question in unified chat until all tasks have sufficient information or user skips
7. Final response: Complete verification results with `qa_sessions` history containing full conversation (all questions and answers in chronological order)

### 8.3 Data Migration

- No data migration required for existing activities
- New `qa_sessions` field is optional (empty array for existing activities)
- Existing activity submissions remain valid

---

## 9. Edge Cases & Error Handling

### 9.1 Edge Cases

1. **User submits activity, Q&A requested, but user closes browser**
   - **Handling:** Q&A state is lost, but activity can be resubmitted. Consider storing Q&A state in sessionStorage for recovery.

2. **AI asks question, user provides irrelevant answer**
   - **Handling:** AI should recognize irrelevant answer and either rephrase question or move to next question. Max 5 questions prevents infinite loops.

3. **Multiple tasks need Q&A, user doesn't answer questions**
   - **Handling:** If user doesn't answer questions (timeout or closes browser), activity submission is cancelled. No activity is saved. User must answer all questions to complete submission.

4. **Q&A timeout (30 seconds of inactivity)**
   - **Handling:** Automatically cancel activity submission. Show message: "Activity submission cancelled due to inactivity. Please answer all questions to complete submission." No activity is saved.

5. **AI service fails during Q&A**
   - **Handling:** Cancel submission, show error message: "Unable to process questions. Please try again." Allow user to retry submission. No activity is saved.

6. **User provides very long answer (>500 words)**
   - **Handling:** Validate answer length, show error if exceeds limit, allow user to shorten answer.

7. **Q&A determines task should be completed, but user already completed it**
   - **Handling:** Check task completion status before updating, don't award points twice, show appropriate feedback.

8. **User answers Q&A but then wants to modify original activity description**
   - **Handling:** User must start new submission with modified description. Q&A is tied to specific activity submission. If user modifies description during Q&A, submission is cancelled and user must start over.

### 9.2 Error Scenarios

1. **Q&A question generation fails**
   - **User Message:** "Unable to generate clarification question. Proceeding with initial verification."
   - **Recovery:** Use initial verification result, log error for investigation.

2. **Q&A response processing fails**
   - **User Message:** "Unable to process your answer. Please try again."
   - **Recovery:** Allow user to retry answer. Submission cannot proceed until answer is processed successfully.

3. **Network error during Q&A**
   - **User Message:** "Connection error during Q&A. Please check your connection and try again."
   - **Recovery:** Preserve Q&A state, allow retry when connection restored.

4. **AI service timeout during Q&A**
   - **User Message:** "Verification is taking longer than expected. Please try again or contact support."
   - **Recovery:** Cancel submission, allow user to retry. Log timeout for monitoring.

### 9.3 Validation Rules

**Q&A Response Validation:**
- Answer must not be empty (after trimming whitespace)
- Answer must not exceed 500 words
- Answer must be valid text (no injection attempts)
- Answer must be provided within 30 seconds of question (timeout)

**Q&A Request Validation:**
- `square_id` must be valid task in bingo card
- `question` must not be empty
- `question_number` must be between 1 and `max_questions`
- `max_questions` must be between 1 and 5

---

## 10. Dependencies & Risks

### 10.1 Dependencies

**Internal:**
- Existing `AITaskVerificationService` implementation
- Existing activity submission endpoint
- Existing frontend activity submission code
- Existing MongoDB database structure

**External:**
- Google Gemini API (for AI Q&A generation)
- Network connectivity for real-time Q&A

**Technical:**
- FastAPI framework
- Pydantic for data validation
- JavaScript for frontend Q&A interface

### 10.2 Risks & Mitigation

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| Q&A increases API costs significantly | High | Medium | Monitor costs, set limits (max 5 questions), optimize prompts |
| Q&A slows down submission process | High | Medium | Optimize AI calls, use efficient prompts, set timeouts |
| Users find Q&A annoying or intrusive | Medium | Medium | Make Q&A clearly optional, allow easy skip, test UX thoroughly |
| Q&A complexity confuses users | Medium | Low | Clear UI, good UX testing, helpful tooltips |
| AI generates irrelevant questions | Medium | Low | Improve prompts, test extensively, allow user feedback |
| Q&A state management issues | Medium | Low | Robust state management, sessionStorage backup, clear error handling |

---

## 11. Implementation Plan

### 11.1 Phases/Milestones

- **Phase 1: Enhanced Response Display (Week 1)**
  - Improve frontend response display
  - Reorganize verification results
  - Test display with various response types
  - Description: Ensure complete response is clearly displayed

- **Phase 2: Backend Q&A Service Extension (Week 1-2)**
  - Extend AITaskVerificationService with Q&A methods
  - Add Q&A domain models
  - Implement Q&A logic and conversation tracking
  - Extend activity submission endpoint
  - Description: Backend support for Q&A functionality

- **Phase 3: Frontend Q&A Interface (Week 2)**
  - Create Q&A chat UI component
  - Implement Q&A state management
  - Integrate Q&A into submission flow
  - Add skip Q&A functionality
  - Description: User-facing Q&A interface

- **Phase 4: Integration & Testing (Week 2-3)**
  - Integrate backend and frontend
  - Test Q&A flows end-to-end
  - Test edge cases and error scenarios
  - Performance testing
  - Description: Complete integration and comprehensive testing

- **Phase 5: Refinement & Polish (Week 3)**
  - UX improvements based on testing
  - Error message refinement
  - Performance optimization
  - Documentation
  - Description: Polish and prepare for launch

### 11.2 Timeline

- **Start Date:** 2026-01-23
- **Target Completion:** 2026-02-13 (3 weeks)
- **Key Milestones:**
  - Week 1: Response display complete, backend Q&A service started
  - Week 2: Backend Q&A complete, frontend Q&A interface complete
  - Week 3: Integration complete, testing complete, ready for review

### 11.3 Resource Requirements

- **Team:** 1-2 backend developers, 1 frontend developer
- **Budget:** Development time only (API costs for testing)
- **Infrastructure:** Existing infrastructure sufficient

---

## 12. Testing Strategy

### 12.1 Testing Approach

**Unit Testing:**
- Test Q&A service methods
- Test Q&A conversation state management
- Test response display rendering
- Test Q&A validation logic

**Integration Testing:**
- Test Q&A flow with AI service
- Test activity submission with Q&A
- Test Q&A with multiple tasks
- Test Q&A skip functionality
- Test Q&A timeout handling

**End-to-End Testing:**
- Test complete Q&A flow: submit → Q&A → verification → results
- Test Q&A for multiple tasks
- Test Q&A skip scenarios
- Test error scenarios
- Test response display with various response types

**User Acceptance Testing (UAT):**
- Test with real users and ambiguous activity descriptions
- Gather feedback on Q&A interface
- Verify Q&A improves verification accuracy
- Test user satisfaction with Q&A feature

### 12.2 Test Scenarios

1. **Response Display - Complete Response**
   - Submit activity, verify all response fields are displayed
   - Verify organized sections are clear
   - Verify all verification results are shown

2. **Q&A - Single Question Flow**
   - Submit ambiguous activity
   - Answer one question
   - Verify task completion after Q&A

3. **Q&A - Multiple Questions Flow**
   - Submit very ambiguous activity
   - Answer multiple questions
   - Verify task completion after Q&A

4. **Q&A - Multiple Tasks**
   - Submit activity matching multiple tasks needing Q&A
   - Complete Q&A for all tasks
   - Verify all tasks verified correctly

5. **Q&A - Skip Q&A**
   - Submit activity triggering Q&A
   - Skip Q&A
   - Verify verification proceeds with initial result

6. **Q&A - Timeout**
   - Submit activity triggering Q&A
   - Wait 30 seconds without answering
   - Verify Q&A times out and verification proceeds

7. **Q&A - Invalid Answer**
   - Submit answer exceeding word limit
   - Verify error message
   - Verify can retry with valid answer

8. **Q&A - AI Service Failure**
   - Simulate AI service failure during Q&A
   - Verify graceful fallback
   - Verify user sees appropriate error message

### 12.3 Performance Testing

**Load Testing:**
- Test Q&A response times under normal load
- Test multiple concurrent Q&A sessions
- Test API cost per Q&A session

**Stress Testing:**
- Test Q&A with maximum questions (5)
- Test Q&A for maximum tasks (all tasks on card)
- Test Q&A timeout scenarios

---

## 13. Launch & Rollout Plan

### 13.1 Launch Strategy

- **Approach:** Direct launch to all users (feature is ready when implementation complete)
- **Target Users:** All users using AI verification service
- **Communication:** Feature available automatically, no separate announcement needed

### 13.2 Rollout Phases

- **Phase 1:** Internal testing and QA
- **Phase 2:** Deploy to production
- **Phase 3:** Monitor usage and gather feedback

### 13.3 Rollback Plan

- **Conditions for Rollback:**
  - Critical bugs affecting verification accuracy
  - Performance issues causing submission failures
  - User confusion or negative feedback
- **Rollback Procedure:**
  1. Disable Q&A feature via configuration
  2. Revert to standard verification flow
  3. Investigate and fix issues
  4. Re-enable when ready

---

## 14. Monitoring & Analytics

### 14.1 Key Metrics to Track

- **Q&A Engagement Rate:** Percentage of verifications triggering Q&A
- **Q&A Completion Rate:** Percentage of Q&A sessions completed
- **Average Questions per Q&A:** Average number of questions per session
- **Q&A Response Time:** Time per question/answer round
- **Verification Accuracy:** Accuracy improvement with Q&A vs. without
- **User Satisfaction:** User feedback on Q&A feature
- **API Costs:** Cost per Q&A session

### 14.2 Monitoring & Alerts

**What to Monitor:**
- Q&A engagement and completion rates
- Q&A response times
- AI service errors during Q&A
- User feedback and satisfaction
- API costs

**Alert Thresholds:**
- Q&A completion rate < 70%: Warning (investigate UX issues)
- Q&A response time P95 > 5 seconds: Warning
- AI service error rate > 5%: Critical alert
- API costs > $0.02 per Q&A session: Warning

### 14.3 Post-Launch Analysis

- Weekly review of Q&A metrics
- User feedback collection
- Accuracy improvement analysis
- Cost analysis and optimization opportunities

---

## 15. Open Questions & Decisions Needed

- **Q1:** What should happen if user closes browser/tab during Q&A?
  - **Decision Needed From:** Product Owner
  - **Current Assumption:** Submission is cancelled, no activity saved, user must start over when returning
  - **Impact:** Affects user experience and data consistency

- **Q2:** Should Q&A history be visible in activity history view?
  - **Decision Needed From:** Product Owner
  - **Current Assumption:** Q&A is part of verification, stored but not prominently displayed in history
  - **Impact:** Affects activity history UI complexity

- **Q3:** Maximum number of questions per task - is 5 appropriate?
  - **Decision Needed From:** Development Team
  - **Current Assumption:** Max 5 questions per task
  - **Impact:** Affects user experience and API costs

- **Q4:** Should Q&A work with mocked verification service for testing?
  - **Decision Needed From:** Development Team
  - **Current Assumption:** Q&A only for AI service
  - **Impact:** Affects testing and development workflow

---

## 16. Alternatives Considered

### 16.1 Alternative 1: Pre-submission Q&A
- **Description:** Ask clarifying questions before initial verification
- **Pros:** More efficient, questions asked upfront
- **Cons:** Don't know which tasks need clarification until verification
- **Why Not Chosen:** Post-verification Q&A is more targeted and efficient

### 16.2 Alternative 2: Asynchronous Q&A
- **Description:** Submit activity, receive Q&A requests later via notifications
- **Pros:** Doesn't block submission flow
- **Cons:** Less immediate, breaks user flow, requires notification system
- **Why Not Chosen:** Synchronous Q&A provides better UX and immediate feedback

### 16.3 Alternative 3: Structured Q&A Forms
- **Description:** Pre-defined questions based on task type, not AI-generated
- **Pros:** More predictable, easier to implement
- **Cons:** Less flexible, may not cover all ambiguity cases
- **Why Not Chosen:** AI-generated questions are more adaptive and contextual

### 16.4 Alternative 4: Optional Q&A with Skip
- **Description:** Allow users to skip Q&A and proceed with initial verification
- **Pros:** More flexible, doesn't force users to answer
- **Cons:** Lower verification accuracy, defeats purpose of Q&A
- **Why Not Chosen:** Q&A is needed for accurate verification, so it must be mandatory when questions are asked

---

## 17. Appendices

### 17.1 Glossary

- **Q&A (Question & Answer):** Interactive clarification process during task verification
- **Q&A Session:** Complete conversation thread for a single task
- **Q&A Request:** AI-generated question requesting user clarification
- **Q&A Response:** User's answer to a clarification question
- **Verification Result:** Final determination of whether task is completed
- **Activity Submission Response:** Complete response object from activity submission endpoint

### 17.2 References

- Backend PRD: `activity_submission_prd.md`
- Frontend PRD: `frontend_activity_submission_prd.md`
- AI Verification PRD: `ai_verification_service_prd.md`
- Backend Code: `backend/app/services/task_verification.py`
- Frontend Code: `frontend/js/submit.js`
- API Endpoint: `backend/app/api/endpoints/activities.py`

### 17.3 Change Log

| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2026-01-23 | 1.0 | Development Team | Initial draft |

---

## Implementation Notes for Developers

### Backend Implementation

**Extending AITaskVerificationService:**

```python
class AITaskVerificationService(TaskVerificationService):
    async def verify_activity_with_qa(
        self,
        activity_description: str,
        bingo_card: BingoCard,
        qa_responses: Optional[List[QAResponse]] = None
    ) -> Tuple[List[TaskVerificationResult], List[QARequest]]:
        """Verify activity and return Q&A requests if needed
        
        Args:
            activity_description: User's activity description
            bingo_card: Bingo card to verify against
            qa_responses: List of Q&A responses (questions and answers) in chronological order
        
        Returns:
            Tuple of (verification_results, qa_requests)
            - verification_results: Complete verification results for all tasks
            - qa_requests: List of QARequest objects (empty if no more questions needed)
        """
        results = []
        qa_requests = []
        
        if qa_responses:
            # We have Q&A responses, process verification with Q&A context
            # Group Q&A responses by task
            qa_by_task = {}
            for qa in qa_responses:
                if qa.square_id not in qa_by_task:
                    qa_by_task[qa.square_id] = []
                qa_by_task[qa.square_id].append(qa)
            
            # Verify each task with its Q&A context
            for square in bingo_card.squares:
                if not square.task:
                    continue
                
                task_qa = qa_by_task.get(square.square_id, [])
                if task_qa:
                    # Process with Q&A context and determine if more questions needed
                    result, next_question = await self._verify_with_qa_and_get_next_question(
                        activity_description,
                        square,
                        task_qa
                    )
                    if next_question:
                        qa_requests.append(next_question)
                else:
                    # No Q&A for this task yet, do initial verification
                    result, qa_request = await self._verify_and_check_qa_needed(
                        activity_description,
                        square
                    )
                    if qa_request:
                        qa_requests.append(qa_request)
                
                results.append(result)
        else:
            # Initial verification - gather all initial questions for all tasks
            for square in bingo_card.squares:
                if not square.task:
                    continue
                
                result, qa_request = await self._verify_and_check_qa_needed(
                    activity_description,
                    square
                )
                if qa_request:
                    qa_requests.append(qa_request)
                
                results.append(result)
        
        return results, qa_requests
    
    async def _verify_with_qa_and_get_next_question(
        self,
        activity_description: str,
        square: BingoSquare,
        qa_responses: List[QAResponse]
    ) -> Tuple[TaskVerificationResult, Optional[QARequest]]:
        """Verify task with Q&A context and determine if more questions needed
        
        Returns:
            Tuple of (verification_result, next_qa_request)
            - verification_result: Current verification result (may be updated after Q&A)
            - next_qa_request: Next question if more info needed, None if sufficient
        """
        # Build conversation history from Q&A responses
        conversation = []
        for qa in qa_responses:
            conversation.append(QAMessage(role="ai", content=qa.question, timestamp=qa.timestamp))
            conversation.append(QAMessage(role="user", content=qa.answer, timestamp=qa.timestamp))
        
        # Check if we have enough information or need more
        prompt = self._build_qa_sufficiency_check_prompt(
            activity_description,
            square,
            conversation
        )
        
        response = await self._call_llm_with_retry(prompt)
        parsed = self._parse_qa_sufficiency_response(response)
        
        if parsed.get("needs_more_info") and len(qa_responses) < 5:  # Max 5 questions per task
            # Generate next question
            next_question = await self._generate_next_question(
                activity_description,
                square,
                conversation,
                parsed.get("reason")
            )
            next_qa_request = QARequest(
                square_id=square.square_id,
                task=square.task,
                question=next_question,
                question_number=len(qa_responses) + 1,
                max_questions=5
            )
            # Return current result (may be incomplete) and next question
            result = await self._verify_with_qa_context(activity_description, square, qa_responses)
            return result, next_qa_request
        else:
            # Sufficient information, complete verification
            result = await self._verify_with_qa_context(activity_description, square, qa_responses)
            return result, None
```

### Frontend Implementation

**Q&A State Management (Unified Chat Approach):**

```javascript
let qaState = {
    isActive: false,  // Whether Q&A chat is currently active
    conversationHistory: [],  // Single array of all messages in chronological order
    currentQuestion: null,  // Current question being asked (QARequest object)
    allQuestions: [],  // All questions that were gathered initially
    answeredQuestions: [],  // Questions that have been answered
    activityDescription: ''  // Original activity description
};

// Initial submission - gather all questions
async function handleInitialSubmission(description) {
    qaState.activityDescription = description;
    
    // Submit activity
    const response = await submitActivity(description);
    
    // Check if Q&A is needed
    if (response.qa_requests && response.qa_requests.length > 0) {
        // Store all initial questions
        qaState.allQuestions = response.qa_requests;
        qaState.isActive = true;
        
        // Display Q&A chat interface next to submission text box
        displayQAChat();
        
        // Show first question
        const firstQuestion = response.qa_requests[0];
        qaState.currentQuestion = firstQuestion;
        addMessageToChat('ai', firstQuestion.question, firstQuestion.task);
    } else {
        // No Q&A needed, show results
        displayFeedback(response);
    }
}

// Handle user answer in unified chat
async function handleQAAnswer(answer) {
    if (!qaState.currentQuestion) return;
    
    // Add user answer to chat
    addMessageToChat('user', answer);
    qaState.answeredQuestions.push({
        question: qaState.currentQuestion,
        answer: answer
    });
    
    // Submit answer to backend
    const response = await submitActivityWithQA({
        description: qaState.activityDescription,
        qa_responses: qaState.answeredQuestions.map(qa => ({
            square_id: qa.question.square_id,
            question: qa.question.question,
            answer: qa.answer
        }))
    });
    
    // Check if more questions needed
    if (response.qa_requests && response.qa_requests.length > 0) {
        // Show next question
        const nextQuestion = response.qa_requests[0];
        qaState.currentQuestion = nextQuestion;
        addMessageToChat('ai', nextQuestion.question, nextQuestion.task);
    } else {
        // All Q&A complete
        qaState.isActive = false;
        hideQAChat();
        displayFeedback(response);
    }
}

// Cancel submission if user doesn't answer
function cancelSubmissionDueToInactivity() {
    qaState.isActive = false;
    hideQAChat();
    displayError('Activity submission cancelled. Please answer all questions to complete submission.');
    // Clear form to allow user to start over
    clearForm();
}

// Add message to unified chat
function addMessageToChat(role, content, taskContext = null) {
    const message = {
        role: role,
        content: content,
        taskContext: taskContext,
        timestamp: new Date()
    };
    qaState.conversationHistory.push(message);
    
    // Update chat UI
    const chatContainer = document.getElementById('qaChatContainer');
    const messageElement = createChatMessageElement(message);
    chatContainer.appendChild(messageElement);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}
```

### Security Considerations

- Sanitize all Q&A user input before processing
- Validate Q&A responses (length, content)
- Rate limit Q&A requests to prevent abuse
- Store Q&A data securely in database
- Log Q&A interactions for audit purposes
