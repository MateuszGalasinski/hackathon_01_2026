# Product Requirements Document: Activity Submission Feature

## Document Metadata
- **Title:** Activity Submission and Task Verification Feature
- **Author:** Development Team
- **Date:** 2026-01-23
- **Status:** Draft
- **Version:** 1.0
- **Stakeholders:** Development Team, Product Owner

---

## 1. Executive Summary

This feature enables users to submit activity descriptions (free-form text) to verify completion of bingo card tasks. The system automatically checks submitted activities against all tasks in the user's current month bingo card, marks completed tasks, assigns points, and provides feedback on how close activities are to fulfilling tasks. The initial implementation uses a mocked task verification service (50% fulfillment rate), with a future migration path to LLM-based verification. Users can view their complete activity history, and the system provides precise clues when activities are close but don't fully meet task requirements.

**Key Metrics:**
- Activity submission success rate > 99%
- Task verification response time < 2 seconds (mocked), < 5 seconds (LLM)
- User engagement: > 70% of users submit at least one activity per week
- Task completion accuracy: > 95% correct task matching (when LLM is implemented)

---

## 2. Problem Statement

### 2.1 Current State
- Users have bingo cards with hidden tasks and clues
- No mechanism exists for users to submit activities and verify task completion
- Users cannot track their workout history
- No automated way to check if activities fulfill bingo tasks
- Points cannot be automatically assigned based on activity submissions

### 2.2 User Impact
- **Affected Users:** All users of the Hidden Gym Bingo application
- **Impact Severity:** High - Core functionality missing
- **Frequency:** Daily - Users need to submit activities regularly to complete bingo cards

### 2.3 Business Impact
- Without activity submission, users cannot complete bingo cards, reducing engagement
- Missing core gamification loop (activity → verification → points → motivation)
- Cannot track user engagement metrics or workout patterns

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
- Enable users to submit activity descriptions via text input
- Automatically verify activities against bingo card tasks for the current month
- Mark tasks as completed and assign points when activities fulfill requirements
- Provide immediate feedback on activity submission results
- Store complete activity history with dates for user review
- Generate precise clues when activities are close but don't fully meet task requirements

### 3.2 Success Metrics
- **Primary Metrics:**
  - Activity submission endpoint availability: 99.9% uptime
  - Task verification accuracy: 95%+ correct matching (LLM implementation)
  - Response time: < 2 seconds for mocked service, < 5 seconds for LLM service
  - User adoption: 70%+ of active users submit at least one activity per week
- **Secondary Metrics:**
  - Average activities submitted per user per month
  - Average tasks completed per user per month
  - User satisfaction with feedback quality
- **Success Definition:** Feature is successful when users can reliably submit activities, receive accurate task completion verification, and view their activity history with clear feedback.

### 3.3 Non-Goals
- Support for submitting activities for past months (only current month)
- Support for editing or deleting submitted activities
- Manual task completion (must be verified through activity submission)
- Activity submission for future dates
- Integration with fitness tracking devices (manual text input only)
- Multi-language support in initial version
- Activity photo uploads or attachments

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **Active Gym User:** Regularly works out and wants to track progress through bingo challenges
- **Casual Fitness Enthusiast:** Engages with fitness activities occasionally and wants motivation through gamification

### 4.2 User Stories
- As a user, I want to submit a text description of my workout activity so that the system can check if it completes any bingo tasks
- As a user, I want to see immediate feedback after submitting an activity so that I know which tasks were completed
- As a user, I want to view my activity history so that I can track my workout progress over time
- As a user, I want to receive precise clues when my activity is close to fulfilling a task so that I know what to adjust
- As a user, I want to see which tasks were completed and points earned so that I can track my bingo card progress
- As a user, I want to submit multiple activities per day so that I can complete multiple tasks

### 4.3 Key Use Cases

1. **Use Case 1: Successful Activity Submission with Task Completion**
   - Scenario: User completes a 5km run and submits the activity
   - Steps:
     1. User navigates to activity submission page
     2. User enters activity description: "I ran 5km today"
     3. User submits the activity
     4. System automatically sets date to current day
     5. System checks activity against all tasks in current month's bingo card
     6. System identifies that activity fulfills task "Run 5km without breaks"
     7. System marks task as completed, assigns 10 points, updates user total points
     8. System returns success response with completed tasks and feedback
   - Expected Outcome: Task is marked complete, 10 points added, user sees confirmation message

2. **Use Case 2: Activity Submission with Close Match (Precise Clue)**
   - Scenario: User runs 4km but task requires 5km
   - Steps:
     1. User submits: "I ran 4km today"
     2. System checks against tasks
     3. System identifies activity is close to "Run 5km without breaks" task
     4. System determines activity doesn't fully meet requirements (4km < 5km)
     5. System generates precise clue: "You're close! The task requires running 5km, but you ran 4km. Try running 1 more kilometer to complete this task."
     6. System returns response with feedback and precise clue
   - Expected Outcome: User receives feedback that activity is close, precise clue about what's missing, task remains incomplete

3. **Use Case 3: Activity Submission Fulfilling Multiple Tasks**
   - Scenario: User's activity description matches multiple tasks
   - Steps:
     1. User submits: "I did 3 sets of 10 pull-ups and then ran 5km"
     2. System checks against all tasks
     3. System identifies activity fulfills both "Complete 3 sets of 10 pull-ups" and "Run 5km without breaks"
     4. System marks both tasks as completed
     5. System assigns 20 points total (10 per task)
     6. System returns response listing all completed tasks
   - Expected Outcome: Multiple tasks completed, points summed, user sees all completed tasks

4. **Use Case 4: Viewing Activity History**
   - Scenario: User wants to review past activities
   - Steps:
     1. User navigates to activity history page
     2. System retrieves all activities for the user, sorted by date (newest first)
     3. System displays activities with date, description, and which tasks were completed
   - Expected Outcome: User sees chronological list of all submitted activities with completion status

5. **Use Case 5: Activity Submission with No Task Matches**
   - Scenario: User submits activity that doesn't match any tasks
   - Steps:
     1. User submits: "I did 20 minutes of stretching"
     2. System checks against all tasks
     3. System determines no tasks are fulfilled
     4. System returns response indicating no tasks completed, with general feedback
   - Expected Outcome: Activity is saved to history, no tasks completed, user receives feedback that activity was logged but didn't complete any tasks

---

## 5. Requirements

### 5.1 Functional Requirements

- **FR-1:** System must accept activity descriptions as free-form text input (max 300 words)
- **FR-2:** System must automatically set activity date to the current day (day of submission)
- **FR-3:** System must check submitted activity against all tasks in user's current month bingo card
- **FR-4:** System must support one activity fulfilling multiple tasks simultaneously
- **FR-5:** System must mark tasks as completed when activity fulfills task requirements
- **FR-6:** System must assign 10 points per completed task to user's total points
- **FR-7:** System must store all submitted activities in user's activity history with date
- **FR-8:** System must provide immediate feedback after activity submission (within 2 seconds for mocked service)
- **FR-9:** System must generate feedback indicating how close activity is to fulfilling each checked task
- **FR-10:** System must generate precise clues when activity is strongly related but doesn't fully fulfill a task
- **FR-11:** System must allow users to view their complete activity history
- **FR-12:** System must display activity history sorted by date (newest first)
- **FR-13:** System must show which tasks were completed for each activity in history
- **FR-14:** System must use mocked task verification service initially (50% fulfillment rate, random)
- **FR-15:** System must be designed to support future migration to LLM-based task verification
- **FR-16:** System must validate activity description length (max 300 words)
- **FR-17:** System must handle activities that don't match any tasks gracefully
- **FR-18:** System must update bingo card task completion status in database
- **FR-19:** System must update user total points in database
- **FR-20:** System must only check activities against current month's bingo card (month determined by activity_date, which is set to current day)

### 5.2 Non-Functional Requirements

- **Performance:**
  - Activity submission endpoint must respond within 2 seconds (mocked service)
  - Activity submission endpoint must respond within 5 seconds (LLM service)
  - Activity history retrieval must respond within 500ms for users with < 1000 activities
  - System must handle 100 concurrent activity submissions
- **Security:**
  - Activity descriptions must be sanitized to prevent injection attacks
  - User authentication/authorization required (validate user_id matches authenticated user)
  - Activity data must be stored securely in database
- **Reliability:**
  - Activity submission success rate must be > 99%
  - System must handle LLM service failures gracefully (fallback or clear error messages)
  - Database transactions must ensure data consistency (activity saved + points updated atomically)
- **Scalability:**
  - System must support 10,000+ users submitting activities daily
  - Database indexes must be optimized for activity history queries
- **Usability:**
  - Feedback messages must be clear and actionable
  - Error messages must be user-friendly and informative

### 5.3 Technical Constraints

- Must integrate with existing FastAPI backend architecture
- Must use existing MongoDB database and models
- Must follow existing domain model patterns (Pydantic BaseModel)
- Must be compatible with existing bingo card structure
- Initial implementation must use mocked service (no LLM dependency for MVP)
- Must support future LLM integration without breaking changes
- Activity descriptions limited to 300 words maximum
- Activities can only be submitted for current day (automatically set)
- **For initial implementation (MVP):** Bingo cards should use 2x2 size (4 tasks total) to keep verification faster and simpler during development and testing. This reduces the number of tasks to check per activity submission, making the mocked service more responsive and easier to test. Full-size cards (e.g., 5x5) will be supported once the feature is stable.

---

## 6. Proposed Solution

### 6.1 Solution Overview

The solution consists of three main components:
1. **Activity Submission API Endpoint:** Accepts activity descriptions, validates input, triggers verification
2. **Task Verification Service:** Checks activities against bingo card tasks (mocked initially, LLM later)
3. **Activity History Service:** Manages storage and retrieval of user activity history

The system follows a service-oriented architecture where the API layer handles HTTP requests/responses, the service layer contains business logic, and the domain layer defines data models. Task verification is abstracted behind an interface to allow easy swapping between mocked and LLM implementations.

**Initial Implementation Scope:**
For the MVP, the system will work with 2x2 bingo cards (4 tasks total). This smaller card size:
- Reduces verification time (checking 4 tasks vs. 25 tasks for a 5x5 card)
- Simplifies testing and debugging
- Keeps response times fast with the mocked service
- Makes it easier to validate the verification logic before scaling up

The implementation will be designed to support any card size, but initial development and testing will focus on 2x2 cards. Once the feature is stable, larger card sizes (e.g., 5x5) can be used without code changes.

### 6.2 Key Features

- **Feature 1: Activity Submission Endpoint**
  - POST endpoint accepting activity description
  - Automatic date assignment (current day)
  - Input validation (length, format)
  - Triggers task verification service
  - Returns immediate feedback with completion status

- **Feature 2: Task Verification Service (Mocked)**
  - Interface-based design for easy LLM migration
  - Mocked implementation: 50% random fulfillment rate (randomly selects ~50% of tasks as "fulfilled")
  - Checks activity against all tasks in current month bingo card
  - **Optimized for 2x2 cards (4 tasks):** Initial implementation assumes 2x2 bingo cards for faster verification. With 4 tasks, the mocked service can check all tasks quickly, keeping response times under 2 seconds. This makes development and testing more efficient.
  - Generates feedback for each task checked
  - Generates precise clues for close matches (simulated: randomly selects 20% of non-fulfilled tasks as "close matches" and generates generic precise clues)
  - Returns list of completed tasks and feedback messages for all tasks checked
  - **Scalability:** Service is designed to work with any card size, but 2x2 is recommended for MVP to ensure fast response times

- **Feature 3: Activity History Management**
  - Stores activities with date, description, and completion results
  - Retrieves user activity history sorted by date
  - Displays which tasks were completed per activity

- **Feature 4: Points and Task Completion Updates**
  - Automatically updates task completion status in bingo card
  - Calculates and assigns points (10 per task)
  - Updates user total points
  - Ensures atomic database updates

### 6.3 User Experience Flow

1. **Activity Submission Flow:**
   ```
   User enters activity description → Submits form → 
   System validates input → Sets date to today → 
   Retrieves current month bingo card → 
   Calls task verification service → 
   Service checks activity against all tasks → 
   Determines completed tasks and generates feedback → 
   Updates database (tasks, points, activity history) → 
   Returns response with results → 
   User sees feedback immediately
   ```

2. **Activity History View Flow:**
   ```
   User navigates to history page → 
   System retrieves user activities from database → 
   Sorts by date (newest first) → 
   Displays activities with date, description, completed tasks → 
   User can review past submissions
   ```

### 6.4 Technical Approach

**Architecture:**
- New API endpoint: `POST /users/{user_id}/activities`
- New API endpoint: `GET /users/{user_id}/activities`
- New service: `TaskVerificationService` (interface + mocked implementation)
- New service: `ActivityHistoryService`
- New domain model: `ActivitySubmission`
- New domain model: `TaskVerificationResult`
- Database collection: `activities` (MongoDB)

**Key Technical Decisions:**
- Use interface/abstract class for task verification to enable easy LLM migration
- Store activity history in separate collection for performance and scalability
- Use database transactions to ensure atomicity of activity save + points update
- Generate feedback messages in service layer, not API layer
- Support batch task completion (one activity → multiple tasks)
- **Use 2x2 bingo cards for MVP:** Initial implementation assumes 2x2 cards (4 tasks) to keep verification fast and development efficient. The code will support any card size, but 2x2 is recommended for initial development and testing to ensure response times stay well under 2 seconds.

**Integration Points:**
- Integrates with existing `BingoCard` model and `bingo_cards` collection
- Integrates with existing `User` model and `users` collection
- Uses existing database connection and configuration
- Follows existing FastAPI router patterns

---

## 7. Design & User Interface

### 7.1 Design Principles
- Immediate feedback: Users see results instantly after submission
- Clear communication: Feedback messages are specific and actionable
- Transparency: Users can see their complete activity history
- Progressive disclosure: Precise clues shown when relevant, not overwhelming

### 7.2 UI/UX Requirements

**Activity Submission Form:**
- Text input field for activity description (max 300 words, character counter)
- Submit button
- Loading state during verification
- Success/error message display area
- Results display showing:
  - Which tasks were completed (if any)
  - Points earned
  - Feedback messages for each checked task
  - Precise clues for close matches

**Activity History Page:**
- List view of activities (newest first)
- Each activity shows:
  - Date of activity
  - Activity description
  - List of tasks completed (if any)
  - Points earned for that activity
- Pagination or infinite scroll for large histories
- Filter/search capability (future enhancement, not in MVP)

### 7.3 Mockups/Wireframes
[To be created - describe key screens: activity submission form, success response, activity history list]

---

## 8. Data & API Requirements

### 8.1 Data Model

**New Domain Models:**

```python
class ActivitySubmission(BaseModel):
    activity_id: Optional[str] = None
    user_id: str
    description: str  # Max 300 words
    activity_date: datetime  # Automatically set to current day (UTC, date only, time set to 00:00:00)
    submitted_at: datetime = Field(default_factory=datetime.utcnow)  # UTC timestamp
    completed_tasks: List[int] = []  # List of square_ids that were completed
    points_earned: int = 0
    verification_results: List[TaskVerificationResult] = []  # Results for all tasks checked (includes completed, close matches, and no matches)

class TaskVerificationResult(BaseModel):
    square_id: int
    task: str
    is_completed: bool
    feedback: str  # General feedback about how close the activity is
    precise_clue: Optional[str] = None  # More specific clue if close but not complete
    confidence_score: Optional[float] = None  # For future LLM implementation
```

**Database Collections:**

- **activities** collection:
  - `_id`: ObjectId
  - `user_id`: string (indexed)
  - `description`: string
  - `activity_date`: datetime (indexed)
  - `submitted_at`: datetime
  - `completed_tasks`: array of integers (square_ids)
  - `points_earned`: integer
  - `verification_results`: array of objects

**Relationships:**
- `ActivitySubmission.user_id` → `User.user_id`
- `ActivitySubmission.completed_tasks` → `BingoSquare.square_id` (in `BingoCard.squares`)
- Activities linked to bingo cards via `user_id` + month extracted from `activity_date` matching `BingoCard.month` (format: "YYYY-MM")
- Note: `activity_date` is stored as UTC datetime with time set to 00:00:00, month extracted as "YYYY-MM" string for matching

### 8.2 API Requirements

**New Endpoints:**

1. **POST `/users/{user_id}/activities`**
   - **Request Body:**
     ```json
     {
       "description": "I ran 5km today"
     }
     ```
   - **Response (200 OK):**
     ```json
     {
       "activity_id": "abc123",
       "user_id": "gym_bro_001",
       "description": "I ran 5km today",
       "activity_date": "2026-01-23T00:00:00Z",
       "submitted_at": "2026-01-23T14:30:00Z",
       "completed_tasks": [1, 5],
       "points_earned": 20,
       "verification_results": [
         {
           "square_id": 1,
           "task": "Run 5km without breaks",
           "is_completed": true,
           "feedback": "Great job! You completed the task by running 5km.",
           "precise_clue": null
         },
         {
           "square_id": 2,
           "task": "Complete 3 sets of 10 pull-ups",
           "is_completed": false,
           "feedback": "Your activity doesn't match this task's requirements.",
           "precise_clue": null
         },
         {
           "square_id": 5,
           "task": "Complete a 5km run",
           "is_completed": true,
           "feedback": "Excellent! Your 5km run completed this task.",
           "precise_clue": null
         }
       ]
     }
     ```
     Note: `verification_results` includes results for ALL tasks in the bingo card, not just matches. This provides complete feedback to the user.
   - **Response (400 Bad Request):** Invalid input (description too long, empty, etc.)
   - **Response (404 Not Found):** User not found or no bingo card for current month
   - **Response (500 Internal Server Error):** Server error during verification

2. **GET `/users/{user_id}/activities`**
   - **Query Parameters:**
     - `limit`: integer (default: 50, max: 100)
     - `offset`: integer (default: 0)
     - `month`: string (optional, format: "YYYY-MM", filters by activity month)
   - **Response (200 OK):**
     ```json
     {
       "activities": [
         {
           "activity_id": "abc123",
           "description": "I ran 5km today",
           "activity_date": "2026-01-23T00:00:00Z",
           "submitted_at": "2026-01-23T14:30:00Z",
           "completed_tasks": [1, 5],
           "points_earned": 20
         },
         ...
       ],
       "total": 150,
       "limit": 50,
       "offset": 0
     }
     ```
   - **Response (404 Not Found):** User not found

### 8.3 Data Migration
- No data migration required (new feature)
- Existing bingo cards and users remain unchanged

---

## 9. Edge Cases & Error Handling

### 9.1 Edge Cases

1. **User submits activity but has no bingo card for current month**
   - **Handling:** Return 404 error with message: "No bingo card found for current month. Please generate a bingo card first."

2. **Activity description is empty or only whitespace**
   - **Handling:** Return 400 error with message: "Activity description cannot be empty."

3. **Activity description exceeds 300 words**
   - **Handling:** Return 400 error with message: "Activity description must be 300 words or less."

4. **Task verification service fails (network error, timeout)**
   - **Handling:** Return 503 error with message: "Task verification service is temporarily unavailable. Please try again later." Activity is not saved.

5. **Database update fails after verification succeeds**
   - **Handling:** Return 500 error, log error, attempt retry. If retry fails, return error but don't save activity (maintain consistency).

6. **User submits same activity description multiple times**
   - **Handling:** Allow it. Each submission is treated independently. If task was already completed, it won't be completed again (check task completion status before updating).

7. **Activity matches task that's already completed**
   - **Handling:** Don't mark as completed again, don't award points again, but still save activity to history. Include in verification_results with `is_completed=False` and feedback indicating task was already completed (e.g., "This task was already completed on [date]"). Still check the activity against the task for feedback purposes.

8. **Activity date falls on month boundary (submitted on last day of month)**
   - **Handling:** Activity date is set to current day. If current day is last day of month, check against that month's bingo card. If submitted on first day of month, check against new month's card.

9. **Multiple activities submitted in same day**
   - **Handling:** Allowed. Each activity is checked independently. User can complete multiple tasks in one day through multiple submissions.

10. **Activity matches task but user already earned max points for that task**
   - **Handling:** Task completion is idempotent. If task already completed, don't award points again, but still log activity.

### 9.2 Error Scenarios

1. **Invalid user_id in URL**
   - **User Message:** "User not found."
   - **Recovery:** User should verify they're using correct user ID or contact support.

2. **Activity submission during system maintenance**
   - **User Message:** "Service temporarily unavailable. Please try again in a few minutes."
   - **Recovery:** User retries submission after maintenance window.

3. **Task verification timeout (LLM service)**
   - **User Message:** "Verification is taking longer than expected. Please try again."
   - **Recovery:** User can retry submission. Consider implementing async processing for future.

4. **Database connection failure**
   - **User Message:** "Unable to save activity. Please try again."
   - **Recovery:** System retries automatically. User can retry if automatic retry fails.

### 9.3 Validation Rules

**Input Validation:**
- Activity description: Required, non-empty string, max 300 words (approximately 2000 characters)
- user_id: Required, must match authenticated user (if authentication implemented)
- Description must not contain only whitespace
- Description should be sanitized to prevent injection attacks
- Word count validation: Count words by splitting on whitespace (300 words = ~2000 characters average)

**Business Rule Validations:**
- User must have a bingo card for the current month
- Activity date must be set to current day (not user-provided)
- Task verification must check against current month's bingo card only
- Points calculation: 10 points per unique completed task (don't double-count)
- Task can only be marked complete once (idempotent completion)

---

## 10. Dependencies & Risks

### 10.1 Dependencies

**Internal:**
- Existing `BingoCard` model and `bingo_cards` collection
- Existing `User` model and `users` collection
- Existing database connection and configuration
- Existing FastAPI application structure
- Existing bingo card generation feature (users need cards to submit activities)

**External:**
- MongoDB database (existing dependency)
- Future: Google Gemini API or similar LLM service (for task verification)
- Future: LLM API client libraries

**Technical:**
- FastAPI framework (existing)
- Pydantic for data validation (existing)
- Python asyncio for async operations (existing)
- MongoDB driver (existing)

### 10.2 Risks & Mitigation

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| LLM API costs become prohibitive | High | Medium | Start with mocked service, implement rate limiting, cache common verifications, monitor costs closely |
| LLM API latency too high for real-time feedback | High | Medium | Use async processing, show loading states, consider queue system for future |
| Task verification accuracy issues (false positives/negatives) | High | Medium | Implement confidence scores, allow manual review option, collect user feedback, iterate on prompts |
| Database performance degrades with large activity history | Medium | Low | Implement pagination, add database indexes, archive old activities if needed |
| Users game the system with vague descriptions | Medium | Medium | Implement validation rules, use precise completion criteria, monitor patterns |
| Activity description injection attacks | High | Low | Sanitize all user input, use parameterized queries, validate data types |
| Race conditions with concurrent submissions | Medium | Low | Use database transactions, implement proper locking, test concurrency scenarios |

---

## 11. Implementation Plan

### 11.1 Phases/Milestones

- **Phase 1: Core Infrastructure (Week 1)**
  - Create domain models (`ActivitySubmission`, `TaskVerificationResult`)
  - Create database collection and indexes
  - Set up service interfaces
  - **Note:** Development and testing will use 2x2 bingo cards (4 tasks) to keep verification fast and simplify initial implementation
  - Description: Establish data models and database structure

- **Phase 2: Mocked Task Verification (Week 1-2)**
  - Implement mocked `TaskVerificationService` (50% fulfillment rate)
  - Implement feedback generation logic
  - Implement precise clue generation for close matches
  - **Optimize for 2x2 cards:** Service should efficiently handle 4 tasks per card. With only 4 tasks to check, verification completes quickly, keeping response times well under 2 seconds.
  - Description: Build task verification service with mocked implementation optimized for 2x2 bingo cards

- **Phase 3: Activity Submission API (Week 2)**
  - Implement `POST /users/{user_id}/activities` endpoint
  - Integrate with task verification service
  - Implement points calculation and database updates
  - Add error handling and validation
  - Description: Build API endpoint for activity submission

- **Phase 4: Activity History API (Week 2-3)**
  - Implement `GET /users/{user_id}/activities` endpoint
  - Add pagination support
  - Implement sorting and filtering
  - Description: Build API endpoint for activity history retrieval

- **Phase 5: Testing & Refinement (Week 3)**
  - Write unit tests for services
  - Write integration tests for API endpoints
  - Test edge cases and error scenarios
  - Performance testing
  - Description: Comprehensive testing and bug fixes

- **Phase 6: Frontend Integration (Week 3-4)**
  - Build activity submission form UI
  - Build activity history view UI
  - Integrate with backend APIs
  - Add loading states and error handling
  - Description: Complete user-facing features

### 11.2 Timeline
- **Start Date:** 2026-01-23
- **Target Launch:** 2026-02-20 (4 weeks)
- **Key Milestones:**
  - Week 1: Domain models and mocked service complete
  - Week 2: API endpoints complete
  - Week 3: Testing complete, frontend integration started
  - Week 4: Frontend complete, final testing, launch

### 11.3 Resource Requirements
- **Team:** 1-2 backend developers, 1 frontend developer
- **Budget:** Development time only (no additional infrastructure costs for MVP)
- **Infrastructure:** Existing MongoDB and FastAPI infrastructure sufficient

---

## 12. Testing Strategy

### 12.1 Testing Approach

**Unit Testing:**
- Test `TaskVerificationService` mocked implementation
- Test feedback generation logic
- Test precise clue generation
- Test points calculation
- Test activity submission validation
- Test edge case handling in services

**Integration Testing:**
- Test activity submission endpoint with various inputs
- Test activity history retrieval endpoint
- Test database operations (save, update, query)
- Test integration between verification service and API
- Test bingo card task completion updates
- Test user points updates

**End-to-End Testing:**
- Test complete flow: submit activity → verification → task completion → points update
- Test activity history retrieval and display
- Test error scenarios end-to-end
- Test concurrent activity submissions

**User Acceptance Testing (UAT):**
- Test with real user activity descriptions
- Verify feedback quality and usefulness
- Verify precise clues are helpful
- Verify activity history is accurate

### 12.2 Test Scenarios

1. **Submit activity that completes one task**
   - Input: "I ran 5km today"
   - Expected: Task marked complete, 10 points added, feedback shown

2. **Submit activity that completes multiple tasks**
   - Input: "I did 3 sets of 10 pull-ups and ran 5km"
   - Expected: Multiple tasks completed, points summed, all feedback shown
   - Note: With 2x2 cards (4 tasks), this scenario tests completing 2 out of 4 tasks

3. **Submit activity with close match (precise clue)**
   - Input: "I ran 4km today" (task requires 5km)
   - Expected: Task not completed, precise clue shown, feedback indicates closeness

4. **Submit activity that matches no tasks**
   - Input: "I did 20 minutes of stretching"
   - Expected: No tasks completed, activity saved, general feedback shown

5. **Submit activity when task already completed**
   - Input: Submit activity that would complete already-completed task
   - Expected: Task not marked complete again, no points awarded, activity still saved

6. **Submit activity with empty description**
   - Input: ""
   - Expected: 400 error, validation message

7. **Submit activity with description > 300 words**
   - Input: Very long description
   - Expected: 400 error, validation message

8. **Retrieve activity history**
   - Input: GET request with user_id
   - Expected: List of activities sorted by date, newest first

9. **Submit activity when no bingo card exists**
   - Input: Activity submission for user without current month card
   - Expected: 404 error, helpful message

10. **Concurrent activity submissions**
    - Input: Multiple simultaneous submissions from same user
    - Expected: All processed correctly, no race conditions, points calculated correctly

### 12.3 Performance Testing

**Load Testing:**
- Test 100 concurrent activity submissions
- Measure response times under load
- Verify database performance with large activity history (1000+ activities per user)
- **Note:** Load testing will use 2x2 bingo cards (4 tasks) to establish baseline performance. With 4 tasks per card, verification should complete quickly even under load, keeping response times well under 2 seconds.

**Stress Testing:**
- Test system behavior at maximum capacity
- Identify bottlenecks
- Test database query performance with indexes

---

## 13. Launch & Rollout Plan

### 13.1 Launch Strategy
- **Approach:** Direct launch to all users (no gradual rollout for MVP)
- **Target Users:** All existing users of Hidden Gym Bingo application
- **Communication:** Announce feature availability in-app and via release notes

### 13.2 Rollout Phases
- **Phase 1:** Internal testing and QA (Week 3)
- **Phase 2:** Beta testing with small user group (optional, if time permits)
- **Phase 3:** Full launch to all users (Week 4)

### 13.3 Rollback Plan
- **Conditions for Rollback:**
  - Critical bugs affecting data integrity
  - Performance issues causing system degradation
  - Security vulnerabilities discovered
- **Rollback Procedure:**
  1. Disable activity submission endpoint (return maintenance message)
  2. Investigate issue
  3. Fix and redeploy, or rollback code changes
  4. Verify system stability
  5. Re-enable feature

---

## 14. Monitoring & Analytics

### 14.1 Key Metrics to Track

- **Activity Submission Rate:** Number of activities submitted per day/week
  - Target: Increasing trend, 70%+ of active users submit at least weekly
  - Measurement: Count of POST requests to `/users/{user_id}/activities`

- **Task Completion Rate:** Percentage of submitted activities that complete at least one task
  - Target: 30-50% (realistic with mocked service, higher with LLM)
  - Measurement: Count of activities with `completed_tasks.length > 0` / total activities

- **Average Points Earned per Activity:** Average points earned per submission
  - Target: 5-15 points (0.5-1.5 tasks completed on average)
  - Measurement: Sum of `points_earned` / count of activities

- **Response Time:** P50, P95, P99 response times for activity submission
  - Target: P95 < 2 seconds (mocked), P95 < 5 seconds (LLM)
  - Measurement: API endpoint response time metrics

- **Error Rate:** Percentage of failed activity submissions
  - Target: < 1%
  - Measurement: 4xx/5xx responses / total requests

- **Activity History Usage:** Percentage of users who view activity history
  - Target: 40%+ of users view history at least once per week
  - Measurement: Count of GET requests to `/users/{user_id}/activities`

### 14.2 Monitoring & Alerts

**What to Monitor:**
- Activity submission endpoint availability and response times
- Database query performance for activity history
- Task verification service response times (when LLM implemented)
- Error rates and types
- Database connection pool usage
- User points calculation accuracy (spot checks)

**Alert Thresholds:**
- Response time P95 > 3 seconds (mocked) or > 8 seconds (LLM): Warning
- Error rate > 5%: Critical alert
- Database connection pool exhaustion: Critical alert
- Activity submission endpoint down: Critical alert

### 14.3 Post-Launch Analysis

**Evaluation Method:**
- Weekly review of key metrics
- User feedback collection
- Analysis of task completion patterns
- Review of precise clue effectiveness

**Review Cadence:**
- Daily monitoring for first week
- Weekly reviews for first month
- Monthly reviews thereafter

**Success Criteria Review:**
- After 2 weeks: Review adoption rates and user feedback
- After 1 month: Comprehensive analysis of all metrics
- Adjust targets and features based on findings

---

## 15. Open Questions & Decisions Needed

- **Q1:** Should there be a limit on number of activities a user can submit per day?
  - **Decision Needed From:** Product Owner
  - **Impact:** Prevents abuse, but may limit legitimate use cases

- **Q2:** Should activities be editable or deletable after submission?
  - **Decision Needed From:** Product Owner
  - **Impact:** User experience vs. data integrity trade-off

- **Q3:** What should happen if user submits activity for a month where bingo card doesn't exist yet?
  - **Decision Needed From:** Development Team
  - **Current Assumption:** Return 404 error with message to generate bingo card first
  - **Alternative Considered:** Auto-generate bingo card, but decided against for MVP to keep behavior explicit

- **Q4:** Should precise clues be shown for all close matches, or only the closest one?
  - **Decision Needed From:** Product Owner
  - **Impact:** User experience and feedback clarity

- **Q5:** When migrating to LLM, should we keep mocked service as fallback?
  - **Decision Needed From:** Development Team
  - **Impact:** Reliability vs. complexity trade-off

---

## 16. Alternatives Considered

### 16.1 Alternative 1: Manual Task Completion
- **Description:** Users manually mark tasks as complete without activity verification
- **Pros:** Simpler implementation, faster to build, no verification logic needed
- **Cons:** No gamification verification, users could cheat, less engaging
- **Why Not Chosen:** Defeats the purpose of the bingo challenge system, reduces engagement and trust

### 16.2 Alternative 2: Structured Activity Input (Forms)
- **Description:** Users fill out structured forms (exercise type, duration, distance, etc.) instead of free-form text
- **Pros:** Easier to verify, more structured data, better for analytics
- **Cons:** Less user-friendly, requires more input fields, less flexible
- **Why Not Chosen:** Free-form text is more natural for users, allows creative descriptions, LLM can parse natural language effectively

### 16.3 Alternative 3: Photo/Video Verification
- **Description:** Users submit photos or videos as proof of activity completion
- **Pros:** Strong verification, visual proof, engaging
- **Cons:** Complex implementation, storage costs, privacy concerns, harder to automate verification
- **Why Not Chosen:** Out of scope for MVP, adds significant complexity, text-based is sufficient for initial version

### 16.4 Alternative 4: Async Activity Processing
- **Description:** Activity submissions are processed asynchronously, users receive notifications when verification completes
- **Pros:** Better for LLM latency, doesn't block user, scalable
- **Cons:** Less immediate feedback, more complex implementation, requires notification system
- **Why Not Chosen:** Immediate feedback is important for user experience, mocked service is fast enough, can migrate to async later if needed

---

## 17. Appendices

### 17.1 Glossary

- **Activity:** A user-submitted description of a workout or fitness activity
- **Activity History:** Chronological record of all activities submitted by a user
- **Bingo Card:** Monthly collection of fitness tasks organized in a grid
- **Bingo Square:** Individual task within a bingo card
- **Task Verification:** Process of checking if an activity description fulfills a bingo task's requirements
- **Precise Clue:** Specific, actionable hint provided when an activity is close to fulfilling a task but doesn't quite meet requirements
- **Completion Criteria:** Detailed, measurable conditions that define when a task is considered complete
- **Mocked Service:** Temporary implementation that simulates task verification with random results (50% fulfillment rate)

### 17.2 References

- Existing PRD: `llm_bingo_generation_prd.md` - Bingo card generation feature
- Existing PRD: `hackathon_app_prd.md` - Overall application architecture
- Domain Models: `backend/app/domain/models.py`
- Bingo Generation Service: `backend/app/services/bingo_generation.py`
- API Endpoints: `backend/app/api/endpoints/bingo.py`

### 17.3 Change Log

| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2026-01-23 | 1.0 | Development Team | Initial draft |

---

## Implementation Notes for Developers

### Service Interface Design

The task verification service should be designed with an interface to allow easy migration from mocked to LLM implementation:

```python
class TaskVerificationService(ABC):
    @abstractmethod
    async def verify_activity(
        self, 
        activity_description: str, 
        bingo_card: BingoCard
    ) -> List[TaskVerificationResult]:
        """Verify activity against all tasks in bingo card"""
        pass
```

### Mocked Implementation Details

The mocked implementation should:
- **Optimized for 2x2 cards:** Designed to efficiently check 4 tasks per bingo card. With only 4 tasks, the verification loop completes quickly, ensuring fast response times.
- Randomly determine fulfillment for 50% of tasks (on average) - use random selection, not sequential
- For each task in the bingo card (typically 4 tasks for 2x2 cards):
  - Randomly decide if fulfilled (50% probability)
  - If not fulfilled, randomly decide if "close match" (20% probability of non-fulfilled tasks)
  - Generate appropriate feedback based on status
- Generate realistic feedback messages:
  - Completed: "Great job! You completed the task: [task description]."
  - Close match: "You're close! [Generic precise clue based on task type, e.g., 'The task requires running 5km, but you need to run a bit more.']"
  - No match: "Your activity doesn't match this task's requirements."
- Generate precise clues for close matches (simulated):
  - Extract task type (running, strength, etc.) from task description
  - Generate generic but helpful clues (e.g., "You need to run 5km" for running tasks, "You need to complete 3 sets" for strength tasks)
- Return results in same format as LLM implementation will (List[TaskVerificationResult] for all tasks)
- Include all tasks in verification_results, not just matches
- **Performance Note:** With 2x2 cards (4 tasks), checking all tasks and generating feedback should complete in < 100ms, well under the 2-second target. This makes the mocked service very responsive during development and testing.

### Database Indexes

Create indexes on:
- `activities.user_id` (for user activity history queries)
- `activities.activity_date` (for date-based queries)
- `activities.user_id + activities.activity_date` (composite for common queries)

### Points Calculation Logic

- Each task is worth 10 points
- If activity completes multiple tasks, sum the points (e.g., 2 tasks = 20 points)
- Points are only awarded once per task (idempotent)
- Update user's `total_points` field atomically with activity save

### Feedback Message Templates

**Completed Task:**
- "Great job! You completed the task: [task description]."

**Close Match (Precise Clue):**
- "You're close! [Precise clue about what's missing]."

**No Match:**
- "Your activity was logged, but it didn't complete any tasks this time. Keep trying!"
