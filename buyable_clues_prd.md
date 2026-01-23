# Product Requirements Document: Buyable Clues Feature

## Document Metadata
- **Title:** Buyable Clues Feature
- **Author:** Development Team
- **Date:** 2026-01-23
- **Status:** Draft
- **Version:** 1.0
- **Stakeholders:** Development Team, Product Owner
- **Related Documents:** 
  - `llm_bingo_generation_prd.md` (bingo generation implementation)
  - `hidden_gym_bingo.md` (main application PRD)
  - `activity_submission_prd.md` (activity submission feature)
  - `bingo_regeneration_prd.md` (bingo card regeneration feature)

---

## 1. Executive Summary

This feature introduces a buyable clues system that allows users to purchase hints about their bingo card tasks using points earned from completing activities. Each user receives one free clue per day (for any chosen task), and can purchase additional clues for 100 points each, up to a maximum of 5 clues per task. Clues are progressively revealing: the first clue is cryptic, the second mentions the activity category, and the third provides specific metrics (time, distance, weight, reps). This feature enhances user engagement by providing a strategic way to discover tasks while maintaining the mystery element that makes the bingo game engaging.

**Key Metrics:**
- Clue generation success rate: >95%
- Clue generation response time: <10 seconds (using existing LLM service)
- Points transaction success rate: 100% (atomic operations)
- User adoption: Track percentage of users who purchase at least one clue per month
- Daily free clue usage: Track percentage of users who claim their daily free clue

---

## 2. Problem Statement

### 2.1 Current State
- Users receive bingo cards with tasks that are initially hidden (only clues are visible)
- Users must complete activities and submit them to discover which tasks they've completed
- There is no way for users to get additional hints about what tasks they need to complete
- Users cannot strategically invest points to get more information about tasks
- The mystery element is all-or-nothing: either the task is hidden or revealed upon completion
- Users may feel stuck or unmotivated if they can't figure out what tasks to attempt

### 2.2 User Impact
- **Affected Users:** All users of the Hidden Gym Bingo application
- **Impact Severity:** High - Enhances user engagement and provides strategic gameplay
- **Frequency:** Regular - Users may want clues daily or when stuck on specific tasks
- **Pain Points Addressed:**
  - Users feeling stuck without knowing what to attempt
  - Lack of strategic options for using earned points
  - No way to get progressive hints about tasks
  - All-or-nothing mystery system limits user agency

### 2.3 Business Impact
- Increases user engagement by providing a new way to interact with tasks
- Creates a points sink, encouraging users to complete more activities to earn points for clues
- Enhances user retention by providing daily engagement opportunity (free daily clue)
- Maintains mystery element while giving users more control
- Potential increase in LLM API usage costs (mitigated by clue limit of 5 per task)
- Provides monetization opportunity if points can be purchased in the future

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
- Enable users to claim one free clue per day for any chosen task (resets at UTC midnight)
- Allow users to purchase additional clues for 100 points each
- Enforce maximum of 5 clues per task
- Generate progressive clues that become more revealing (cryptic → category → metrics)
- Display clue count on homepage for each task
- Provide task view modal showing all clues and purchase option
- Integrate with existing points system (points earned from task completion)
- Track daily free clue usage per user (stored in User model for persistence across card regenerations)
- Generate clues using existing LLM service (Gemini) with immediate response

### 3.2 Success Metrics
- **Primary Metrics:**
  - Clue generation success rate: >95%
  - Clue generation response time: <10 seconds
  - Points transaction success rate: 100% (atomic operations, no lost points)
  - Daily free clue claim rate: Track percentage of active users who claim free clue daily
  - Paid clue purchase rate: Track percentage of users who purchase at least one clue per month
  - Average clues purchased per user per month
- **Secondary Metrics:**
  - User engagement: Increase in task completion attempts after clue purchase
  - Points economy: Average points spent on clues vs. points earned
  - Clue quality: User satisfaction with clue helpfulness (future survey)
- **Success Definition:**
  Feature is successful when users can reliably claim free daily clues, purchase additional clues with points, receive progressively revealing hints, and the system maintains data integrity with no points loss or clue generation failures.

### 3.3 Non-Goals
- Allowing users to purchase clues with real money (points only, for now)
- Clue generation for past months' bingo cards (only current month)
- Unlimited clues per task (capped at 5)
- Clue preview before purchase (immediate generation and purchase)
- Refunding points for clues (no refund mechanism)
- Sharing clues between users
- Clue editing or deletion by users
- Different clue prices for different tasks (fixed 100 points)
- Clue generation queue or async processing (immediate synchronous generation)

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **Curious Explorer:** Wants to discover tasks quickly and is willing to spend points on clues
- **Strategic Player:** Carefully manages points and uses free daily clues strategically
- **Stuck User:** Can't figure out what tasks to attempt and needs hints to progress
- **Points Hoarder:** Has accumulated many points and wants to use them meaningfully
- **Daily Engager:** Regularly claims free daily clues to maximize value

### 4.2 User Stories
- As a user, I want to claim one free clue per day for any task so that I can get hints without spending points
- As a user, I want to see how many clues I've already purchased for each task on the homepage so that I know my progress
- As a user, I want to purchase additional clues for 100 points when I need more hints so that I can discover tasks faster
- As a user, I want clues to become progressively more revealing so that I get better hints as I invest more
- As a user, I want to see all my clues for a task in one place so that I can review what I know
- As a user, I want my free daily clue to reset at midnight UTC so that I can claim it again the next day
- As a user, I want my clue purchase history to persist even if I regenerate my bingo card so that my investment isn't lost
- As a user, I want to know if I have enough points before attempting to buy a clue so that I don't waste time
- As a user, I want immediate clue generation when I purchase so that I can see the hint right away

### 4.3 Key Use Cases

**Use Case 1: Claim Free Daily Clue**
1. User views homepage and sees task with clue count indicator
2. User clicks on task to open task view modal
3. User sees "Get Free Clue" button (if not already claimed today)
4. User clicks button
5. System checks if free clue already claimed today (for any task)
6. If not claimed, system generates clue and adds to task
7. System records free clue claim in User model (date + task identifier)
8. Modal updates to show new clue and updated clue count
9. "Get Free Clue" button becomes disabled for all tasks until next day

**Use Case 2: Purchase Clue with Points**
1. User views task in modal and sees existing clues
2. User sees "Buy Clue (100 points)" button
3. User clicks button
4. System checks user's point balance (must have >= 100 points)
5. System checks if maximum clues reached (must have < 5 clues)
6. If valid, system deducts 100 points from user's total_points
7. System generates new clue (considering all existing clues)
8. System adds clue to task's clue list
9. System updates clue count on homepage
10. Modal shows new clue and updated point balance

**Use Case 3: View All Clues for Task**
1. User clicks on task from homepage
2. Task view modal opens
3. Modal displays all clues purchased/claimed for this task (ordered chronologically)
4. User can see which clues were free vs. purchased
5. User can see clue count and remaining purchase capacity

**Use Case 4: Insufficient Points**
1. User attempts to purchase clue
2. System checks point balance (user has < 100 points)
3. System returns error: "Insufficient points. You need 100 points to buy a clue."
4. Button is disabled or shows error message
5. User is directed to complete activities to earn points

**Use Case 5: Maximum Clues Reached**
1. User has already purchased 4 clues for a task (plus 1 free = 5 total)
2. User attempts to purchase another clue
3. System checks clue count (already at maximum of 5)
4. System returns error: "Maximum clues reached for this task (5 clues)."
5. Purchase button is disabled or hidden

---

## 5. Functional Requirements

### 5.1 Free Daily Clue
- **Eligibility:** Each user can claim one free clue per day total (for any chosen task)
- **Reset Time:** Free clue eligibility resets at UTC midnight (00:00:00 UTC)
- **Scope:** Free clue is per-day (not per-task), meaning user can claim free clue for one task today, and a different task tomorrow
- **Tracking:** Free clue claims are tracked in User model with:
  - Date of claim (UTC date) - single date field indicating when free clue was last claimed
  - Task identifier (square_id + month combination) - which task received the free clue
- **Persistence:** Free clue history persists even if bingo card is regenerated (tracked by task identifier, not card_id)
- **Validation:** System must check if free clue already claimed on current UTC date (regardless of which task) before allowing claim
- **Generation:** Free clue follows same generation rules as paid clues (progressive reveal based on clue number)

### 5.2 Paid Clues
- **Price:** Fixed price of 100 points per clue
- **Maximum:** Maximum of 5 total clues per task (including free clue)
- **Payment:** Points are deducted immediately upon purchase (atomic transaction)
- **Validation:** 
  - User must have >= 100 points in total_points
  - Task must have < 5 clues
  - Purchase must be for current month's bingo card
- **Refund Policy:** No refunds for purchased clues
- **Transaction:** Points deduction and clue addition must be atomic (both succeed or both fail)

### 5.3 Clue Generation
- **Service:** Uses existing LLM service (Gemini via BingoGenerationService)
- **Input:** 
  - Task description (hidden from user)
  - All existing clues for this task (to avoid duplication and ensure progression)
  - Clue number (1st, 2nd, 3rd, 4th, 5th)
- **Progression Rules:**
  - **1st Clue:** Very cryptic, doesn't obviously point to the task
  - **2nd Clue:** Mentions specific category (e.g., "strength training", "cardio", "social activity", "flexibility", etc.)
  - **3rd Clue:** Mentions specific metrics (time, distance, weight, number of reps)
  - **4th-5th Clues:** Can provide additional hints without fully revealing the task
- **Uniqueness:** Each clue must be unique and not duplicate previous clues
- **Context Awareness:** Clue generation must consider all existing clues to ensure progressive reveal
- **Response Time:** Clue generation must complete within 10 seconds
- **Error Handling:** If generation fails, transaction is rolled back (points not deducted)

### 5.4 Clue Display
- **Homepage:** 
  - Each task shows clue count badge (e.g., "3 clues")
  - Count includes both free and paid clues
  - Count updates immediately after purchase/claim
- **Task View Modal:**
  - Displays all clues in chronological order (oldest to newest)
  - Indicates which clues were free vs. purchased (optional visual distinction)
  - Shows current clue count and remaining capacity (e.g., "3/5 clues")
  - Shows user's current point balance
  - Displays "Get Free Clue" button (enabled if not claimed today, disabled if already claimed)
  - Displays "Buy Clue (100 points)" button (enabled if < 5 clues and user has >= 100 points)
- **Clue Format:** Each clue displayed as a card or list item with clear visual separation

### 5.5 Points System Integration
- **Source:** Points come from completing tasks (10 points per task, stored in User.total_points)
- **Deduction:** Points are deducted atomically when clue is purchased
- **Balance Check:** System must verify sufficient balance before allowing purchase
- **Transaction Safety:** Points deduction and clue addition must be in same transaction (MongoDB atomic operation)
- **Balance Display:** User's current point balance shown in task modal
- **History:** Points spent on clues are tracked (implicitly via clue purchase records, no separate transaction log required for MVP)

---

## 6. Technical Requirements

### 6.1 Data Model Changes

**BingoSquare Model (app/domain/models.py):**
- Add `purchased_clues: List[str] = Field(default_factory=list)` - List of clue texts purchased/claimed for this square
- Clues are stored directly in the BingoSquare to keep them bound to the bingo card
- Each clue is a string containing the clue text
- Clues are ordered by purchase/claim time (first in list = first clue, etc.)

**User Model (app/domain/models.py):**
- Add `daily_free_clue_claims: Dict[str, str] = Field(default_factory=dict)` - Maps claim date to task identifier
  - Key format: UTC date string `"YYYY-MM-DD"` (e.g., `"2026-01-23"`)
  - Value format: `"{month}:{square_id}"` (e.g., `"2026-01:3"`) - which task received the free clue
- This allows tracking free clue claims even if bingo card is regenerated
- Only one entry per date (one free clue per day total)
- User.total_points already exists and will be used for purchases

**Database Considerations:**
- Clues stored in BingoSquare are lost if card is regenerated (by design - clues are for specific card)
- Free clue claim history in User model persists across regenerations
- When card is regenerated, new BingoSquare objects are created without clues
- User can claim free clue again for "same" task (same square_id in new card) if it's a new day

### 6.2 API Endpoints

**POST `/users/{user_id}/bingo/{month}/tasks/{square_id}/clues/free`**
- Claims free daily clue for specified task
- **Request:** No body required
- **Response:** 
  - `clue: str` - Generated clue text
  - `clue_count: int` - Updated clue count for this task
  - `next_free_clue_available: str` - UTC date when next free clue available (ISO format)
- **Errors:**
  - 404: User, bingo card, or task not found
  - 400: Free clue already claimed today for this task
  - 400: Maximum clues (5) already reached
  - 500: Clue generation failed

**POST `/users/{user_id}/bingo/{month}/tasks/{square_id}/clues/purchase`**
- Purchases a clue for 100 points
- **Request:** No body required
- **Response:**
  - `clue: str` - Generated clue text
  - `clue_count: int` - Updated clue count for this task
  - `points_remaining: int` - User's remaining point balance
- **Errors:**
  - 404: User, bingo card, or task not found
  - 400: Insufficient points (< 100)
  - 400: Maximum clues (5) already reached
  - 500: Clue generation failed
  - 500: Points transaction failed

**GET `/users/{user_id}/bingo/{month}/tasks/{square_id}/clues`**
- Gets all clues for a specific task
- **Request:** No body required
- **Response:**
  - `clues: List[str]` - All clues for this task (ordered chronologically)
  - `clue_count: int` - Total number of clues
  - `can_claim_free: bool` - Whether free clue can be claimed today
  - `next_free_clue_available: str` - UTC date when next free clue available (if not available today)
  - `can_purchase: bool` - Whether user can purchase clue (has points and < 5 clues)
  - `user_points: int` - User's current point balance

### 6.3 Clue Generation Service

**New Service: `ClueGenerationService` (app/services/clue_generation.py)**
- **Dependencies:** 
  - Uses existing `BingoGenerationService` for LLM access
  - Or directly uses Gemini client (shared with bingo generation)
- **Method: `generate_clue(task: str, existing_clues: List[str], clue_number: int) -> str`**
  - Takes task description, all existing clues, and clue number (1-5)
  - Generates prompt that includes:
    - Task description
    - All existing clues (to avoid duplication)
    - Clue number and progression rules
    - Instructions for appropriate reveal level
  - Calls LLM with structured prompt
  - Returns generated clue text
  - Handles errors and retries (similar to bingo generation)

**Prompt Template:**
- System prompt explains progression rules (1st cryptic, 2nd category, 3rd metrics, etc.)
- Includes all existing clues to ensure uniqueness and progression
- Task description provided for context
- Response must be a single clue text (not JSON)

### 6.4 Frontend Components

**Homepage Updates (frontend/index.html, frontend/js/bingo.js):**
- Add clue count badge to each task square
- Badge shows number (e.g., "3 clues")
- Badge updates after clue purchase/claim (via polling or WebSocket if available)
- Clicking task opens task view modal

**Task View Modal (new component):**
- Modal displays when user clicks on task
- Shows all clues in list/card format
- Shows "Get Free Clue" button (state managed by API response)
- Shows "Buy Clue (100 points)" button (state managed by API response)
- Shows user's point balance
- Shows clue count and capacity (e.g., "3/5 clues")
- Handles API calls for claiming/purchasing clues
- Updates UI immediately after successful operations
- Displays error messages for failed operations

**API Integration (frontend/js/bingo.js or new file):**
- Functions for:
  - `claimFreeClue(userId, month, squareId)` - POST to free clue endpoint
  - `purchaseClue(userId, month, squareId)` - POST to purchase endpoint
  - `getClues(userId, month, squareId)` - GET clues endpoint
- Error handling and user feedback
- Loading states during clue generation

---

## 7. User Interface & Experience

### 7.1 Homepage Integration
- Each task square on the bingo card displays a small badge showing clue count
- Badge format: "X clues" where X is the number of clues (0-5)
- Badge positioned in corner of task square (e.g., top-right)
- Badge updates in real-time after clue purchase/claim
- Clicking anywhere on task square opens task view modal
- Visual indication if task has maximum clues (e.g., badge shows "5 clues" with different color)

### 7.2 Task View Modal
- **Layout:**
  - Header: Task identifier or placeholder (since task is hidden)
  - Clue list section: Scrollable list of all clues
  - Action section: Buttons for claiming/purchasing clues
  - Footer: User's point balance and clue capacity info
- **Clue List:**
  - Each clue displayed as a card or list item
  - Clues ordered chronologically (oldest first)
  - Optional: Visual indicator for free vs. purchased clues
  - Empty state: "No clues yet. Claim your free daily clue or purchase one to get started!"
- **Buttons:**
  - "Get Free Clue" button:
    - Enabled: If free clue not claimed today and < 5 clues
    - Disabled: If already claimed today (shows "Claimed today" or "Available tomorrow")
    - Loading state during generation
  - "Buy Clue (100 points)" button:
    - Enabled: If user has >= 100 points and < 5 clues
    - Disabled: If insufficient points (shows "Need 100 points")
    - Disabled: If maximum clues reached (shows "Maximum reached")
    - Loading state during purchase and generation
- **Feedback:**
  - Success: Toast/notification when clue is successfully added
  - Error: Clear error message for failures
  - Loading: Spinner or progress indicator during clue generation

### 7.3 Clue Display
- Clues displayed as readable text cards
- Each clue card shows:
  - Clue text (main content)
  - Optional: Timestamp of when clue was obtained
  - Optional: "Free" or "Purchased" badge
- Clues are visually distinct from task description (when task is revealed)
- Clue text is styled for readability (appropriate font size, line height)

### 7.4 Purchase Flow
1. User clicks "Buy Clue (100 points)" button
2. Button shows loading state
3. API call made to purchase endpoint
4. If successful:
   - New clue appears in clue list
   - Clue count badge updates
   - Point balance updates
   - Success message shown
5. If failed:
   - Error message displayed
   - Button returns to normal state
   - User can retry if appropriate
6. Modal remains open so user can see new clue immediately

---

## 8. Edge Cases & Error Handling

### 8.1 Insufficient Points
- **Scenario:** User attempts to purchase clue but has < 100 points
- **Detection:** API validates point balance before processing
- **Response:** Return 400 error with message "Insufficient points. You need 100 points to buy a clue. You currently have {current_points} points."
- **UI:** Button disabled or shows error message, user directed to complete activities

### 8.2 Maximum Clues Reached
- **Scenario:** User attempts to purchase/claim clue but already has 5 clues
- **Detection:** API validates clue count before processing
- **Response:** Return 400 error with message "Maximum clues reached for this task (5 clues)."
- **UI:** Purchase and free clue buttons disabled or hidden

### 8.3 Daily Free Clue Already Used
- **Scenario:** User attempts to claim free clue but already claimed today (for any task)
- **Detection:** API checks User.daily_free_clue_claims for current UTC date (checks date, not task-specific)
- **Response:** Return 400 error with message "Free clue already claimed today. Next free clue available on {next_date}."
- **UI:** "Get Free Clue" button disabled for all tasks, shows "Claimed today" or countdown

### 8.4 Clue Generation Failures
- **Scenario:** LLM service fails or times out during clue generation
- **Detection:** Catch exceptions from LLM service
- **Response:** 
  - For free clue: Return 500 error, do NOT record claim in User model
  - For paid clue: Return 500 error, do NOT deduct points (transaction rollback)
- **Retry Logic:** Similar to bingo generation - exponential backoff, max 3 retries
- **UI:** Show error message "Clue generation failed. Please try again."

### 8.5 Bingo Card Regeneration
- **Scenario:** User regenerates bingo card, losing all clues stored in BingoSquare
- **Behavior:** 
  - Clues in old BingoSquare are lost (by design - clues are for specific card)
  - Free clue claim history in User model persists (tracked by month:square_id)
  - User can claim free clue again for "same" task (same square_id) if it's a new day
  - User cannot reclaim free clue on same day even after regeneration
- **Rationale:** Prevents abuse of free clues by regenerating cards
- **User Communication:** If user regenerates, they lose purchased clues (this is expected behavior)

### 8.6 Concurrent Purchases
- **Scenario:** User rapidly clicks purchase button multiple times
- **Prevention:** 
  - Disable button immediately on click (client-side)
  - Use atomic MongoDB operations (server-side)
  - Check clue count and points balance in same transaction
- **Result:** Only first request succeeds, subsequent requests fail validation

### 8.7 Points Balance Race Condition
- **Scenario:** User's points balance changes between validation and deduction
- **Prevention:** Use MongoDB atomic $inc operation with condition
- **Implementation:** `update_one` with `$inc` and `$gte` condition ensures atomicity
- **Fallback:** If atomic operation fails, return error without deducting points

### 8.8 Invalid Task or Card
- **Scenario:** User attempts to get clues for non-existent task or wrong month
- **Detection:** Validate task exists in bingo card before processing
- **Response:** Return 404 error with message "Task not found" or "Bingo card not found"
- **UI:** Show error message, close modal or redirect to homepage

### 8.9 Clue Generation Timeout
- **Scenario:** LLM service takes > 10 seconds to respond
- **Detection:** Set timeout on LLM API call
- **Response:** Treat as generation failure, rollback transaction
- **Retry:** User can retry, but system should log timeout for monitoring

---

## 9. Implementation Plan

### 9.1 Phase 1: Backend Foundation
**Duration:** 2-3 days
- Update `BingoSquare` model to include `purchased_clues: List[str]`
- Update `User` model to include `daily_free_clue_claims: Dict[str, str]`
- Create database migration script (if needed) or ensure models are backward compatible
- Update existing code that creates BingoSquare to initialize empty clues list
- Test model changes with existing bingo card operations

### 9.2 Phase 2: Clue Generation
**Duration:** 3-4 days
- Create `ClueGenerationService` in `app/services/clue_generation.py`
- Implement prompt template with progression rules
- Integrate with existing Gemini client (reuse from BingoGenerationService)
- Implement clue generation method that considers existing clues
- Add error handling and retry logic
- Unit tests for clue generation with various scenarios
- Test progression (1st cryptic, 2nd category, 3rd metrics)

### 9.3 Phase 3: API Endpoints
**Duration:** 3-4 days
- Create new router file `app/api/endpoints/clues.py` or add to existing router
- Implement `POST /users/{user_id}/bingo/{month}/tasks/{square_id}/clues/free`
- Implement `POST /users/{user_id}/bingo/{month}/tasks/{square_id}/clues/purchase`
- Implement `GET /users/{user_id}/bingo/{month}/tasks/{square_id}/clues`
- Add validation for all edge cases
- Implement atomic transactions for points deduction
- Add comprehensive error handling
- Integration tests for all endpoints

### 9.4 Phase 4: Frontend Integration
**Duration:** 4-5 days
- Update homepage to display clue count badges on tasks
- Create task view modal component
- Implement API client functions for clue operations
- Add UI for displaying clues
- Implement button states and loading indicators
- Add error handling and user feedback
- Update bingo.js to handle clue-related interactions
- Style modal and clue display components
- Test user flows end-to-end

### 9.5 Phase 5: Testing & Refinement
**Duration:** 2-3 days
- End-to-end testing of all user flows
- Test edge cases (insufficient points, max clues, etc.)
- Test bingo card regeneration scenario
- Performance testing (clue generation response time)
- User acceptance testing
- Bug fixes and refinements
- Documentation updates

---

## 10. Testing Requirements

### 10.1 Unit Tests
- **ClueGenerationService:**
  - Test clue generation for 1st clue (cryptic)
  - Test clue generation for 2nd clue (category mentioned)
  - Test clue generation for 3rd clue (metrics mentioned)
  - Test clue generation considers existing clues (no duplicates)
  - Test clue generation with empty existing clues list
  - Test error handling for LLM failures
  - Test retry logic
- **Model Validation:**
  - Test BingoSquare with clues list
  - Test User with daily_free_clue_claims dict
  - Test model serialization/deserialization
- **Utility Functions:**
  - Test free clue eligibility check (UTC date comparison)
  - Test task identifier format (month:square_id)

### 10.2 Integration Tests
- **Free Clue Endpoint:**
  - Test successful free clue claim
  - Test free clue already claimed today (error)
  - Test free clue after UTC midnight (success)
  - Test free clue when max clues reached (error)
  - Test free clue generation failure (rollback)
- **Purchase Clue Endpoint:**
  - Test successful purchase with sufficient points
  - Test purchase with insufficient points (error)
  - Test purchase when max clues reached (error)
  - Test points deduction is atomic
  - Test purchase generation failure (points not deducted)
- **Get Clues Endpoint:**
  - Test retrieving clues for task
  - Test empty clues list
  - Test clue ordering (chronological)
  - Test can_claim_free and can_purchase flags
- **Bingo Card Regeneration:**
  - Test free clue claim history persists after regeneration
  - Test clues are lost after regeneration (expected)
  - Test can claim free clue again after regeneration if new day

### 10.3 User Acceptance Tests
- **Happy Path:**
  1. User claims free daily clue → sees clue appear
  2. User purchases clue with points → sees clue and updated balance
  3. User views all clues in modal → sees all clues listed
  4. User sees clue count on homepage → count updates after purchase
- **Edge Cases:**
  1. User tries to purchase with insufficient points → sees error message
  2. User tries to claim free clue twice in same day → sees "already claimed" message
  3. User purchases 5th clue → purchase button disabled
  4. User regenerates bingo card → loses clues but can claim free clue again next day
- **Progression:**
  1. User gets 1st clue → very cryptic
  2. User gets 2nd clue → mentions category
  3. User gets 3rd clue → mentions metrics
  4. Clues are progressively more revealing

---

## 11. Performance Considerations

- **Clue Generation:**
  - Target response time: < 10 seconds (matching bingo generation service)
  - Use existing LLM service infrastructure (shared with bingo generation)
  - Implement caching if same task/clue combination requested (unlikely but possible)
  - Monitor LLM API usage and costs
- **Database Operations:**
  - Points deduction uses atomic MongoDB operations (efficient)
  - Clue storage in BingoSquare is efficient (list append operation)
  - Free clue claim tracking in User model uses simple dict lookup (O(1))
  - No additional indexes required for MVP (existing indexes sufficient)
- **Frontend:**
  - Modal loads clues on demand (not pre-loaded)
  - Clue count badges update via API call (consider polling or WebSocket for real-time updates)
  - Minimize API calls by batching if multiple operations needed
- **Scalability:**
  - Clue generation is stateless (can scale horizontally)
  - Database operations are atomic and efficient
  - No significant performance bottlenecks expected for MVP scale

---

## 12. Security & Privacy

- **Points System:**
  - Points deduction must be atomic (prevent double-spending)
  - Validate user ownership of bingo card before allowing clue operations
  - Prevent users from manipulating point balances (server-side validation only)
- **Access Control:**
  - Users can only access clues for their own bingo cards
  - Validate user_id matches bingo card ownership
  - Prevent unauthorized clue generation (rate limiting if needed)
- **Data Privacy:**
  - Clues are user-specific (stored in user's bingo card)
  - Free clue claim history is user-specific (stored in User model)
  - No sharing of clues between users
- **Input Validation:**
  - Validate all API inputs (user_id, month, square_id)
  - Sanitize clue text from LLM (similar to bingo generation)
  - Prevent injection attacks in API endpoints
- **Rate Limiting:**
  - Consider rate limiting on clue generation endpoints (prevent abuse)
  - Limit free clue claims to prevent gaming the system
  - Monitor for unusual patterns (e.g., rapid clue purchases)

---

## 13. Future Enhancements

- **Clue Quality Improvements:**
  - User feedback on clue helpfulness (thumbs up/down)
  - Machine learning to improve clue quality based on feedback
  - A/B testing different clue generation strategies
- **Social Features:**
  - Share clues with friends (optional)
  - Leaderboard for clue usage
  - Community-generated clues (user-submitted hints)
- **Advanced Clue Types:**
  - Visual clues (images or diagrams)
  - Audio clues
  - Location-based clues
- **Pricing Flexibility:**
  - Dynamic pricing based on task difficulty
  - Discounts for bulk purchases
  - Subscription model for unlimited clues
- **Analytics:**
  - Track which clues lead to task completion
  - Analyze clue progression effectiveness
  - User behavior analytics (when do users buy clues?)
- **Gamification:**
  - Achievements for clue usage milestones
  - Badges for strategic clue usage
  - Clue collection rewards

---

## Appendix A: Data Model Schema

### BingoSquare Model (Updated)
```python
class BingoSquare(BaseModel):
    square_id: int
    task: Optional[str] = None
    clue: Optional[str] = None  # Original clue from bingo generation
    completion_criteria: Optional[str] = None
    is_completed: bool = False
    completed_at: Optional[datetime] = None
    points: int = 0
    visibility: VisibilityState = VisibilityState.HIDDEN
    purchased_clues: List[str] = Field(default_factory=list)  # NEW: List of purchased/claimed clues
```

### User Model (Updated)
```python
class User(BaseModel):
    user_id: str
    username: str
    fitness_preferences: dict = Field(default_factory=dict)
    sport_profile: Optional[str] = None
    exploration_rate: float = Field(default=50.0, ge=0.0, le=100.0)
    total_points: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    daily_free_clue_claims: Dict[str, str] = Field(default_factory=dict)  # NEW: Maps "YYYY-MM-DD" to "month:square_id" (date -> task that received free clue)
```

### Example Data Structures

**BingoSquare with clues:**
```json
{
  "square_id": 3,
  "task": "Run 5km without breaks",
  "clue": "Endurance cardio challenge",
  "purchased_clues": [
    "A test of your staying power",
    "Cardio activity requiring sustained effort",
    "Cover a distance of 5 kilometers"
  ],
  "is_completed": false,
  "points": 10
}
```

**User with free clue claims:**
```json
{
  "user_id": "gym_bro_001",
  "total_points": 250,
  "daily_free_clue_claims": {
    "2026-01-23": "2026-01:3",
    "2026-01-22": "2026-01:1"
  }
}
```

---

## Appendix B: API Specification

### POST /users/{user_id}/bingo/{month}/tasks/{square_id}/clues/free

**Description:** Claim free daily clue for a task

**Path Parameters:**
- `user_id` (string, required): User identifier
- `month` (string, required): Month in format "YYYY-MM"
- `square_id` (integer, required): Task square ID

**Request Body:** None

**Response 200:**
```json
{
  "clue": "A test of your staying power",
  "clue_count": 1,
  "next_free_clue_available": "2026-01-24T00:00:00Z"
}
```

**Response 400 (Already claimed):**
```json
{
  "detail": "Free clue already claimed today. Next free clue available on 2026-01-24."
}
```

**Response 400 (Max clues):**
```json
{
  "detail": "Maximum clues reached for this task (5 clues)."
}
```

**Response 500:**
```json
{
  "detail": "Clue generation failed. Please try again."
}
```

### POST /users/{user_id}/bingo/{month}/tasks/{square_id}/clues/purchase

**Description:** Purchase a clue for 100 points

**Path Parameters:**
- `user_id` (string, required): User identifier
- `month` (string, required): Month in format "YYYY-MM"
- `square_id` (integer, required): Task square ID

**Request Body:** None

**Response 200:**
```json
{
  "clue": "Cardio activity requiring sustained effort",
  "clue_count": 2,
  "points_remaining": 150
}
```

**Response 400 (Insufficient points):**
```json
{
  "detail": "Insufficient points. You need 100 points to buy a clue. You currently have 50 points."
}
```

**Response 400 (Max clues):**
```json
{
  "detail": "Maximum clues reached for this task (5 clues)."
}
```

**Response 500:**
```json
{
  "detail": "Clue generation failed. Please try again."
}
```

### GET /users/{user_id}/bingo/{month}/tasks/{square_id}/clues

**Description:** Get all clues for a task

**Path Parameters:**
- `user_id` (string, required): User identifier
- `month` (string, required): Month in format "YYYY-MM"
- `square_id` (integer, required): Task square ID

**Response 200:**
```json
{
  "clues": [
    "A test of your staying power",
    "Cardio activity requiring sustained effort",
    "Cover a distance of 5 kilometers"
  ],
  "clue_count": 3,
  "can_claim_free": false,
  "next_free_clue_available": "2026-01-24T00:00:00Z",
  "can_purchase": true,
  "user_points": 150
}
```

---

## Appendix C: Clue Generation Examples

### Example Task: "Run 5km without breaks"

**1st Clue (Cryptic):**
- "A test of your staying power"
- "Endurance awaits those who persist"
- "Keep moving forward without pause"

**2nd Clue (Category):**
- "Cardio activity requiring sustained effort"
- "Aerobic exercise that challenges your cardiovascular system"
- "Running-based endurance challenge"

**3rd Clue (Metrics):**
- "Cover a distance of 5 kilometers"
- "Run continuously for 5km without stopping"
- "Complete 5 kilometers in one continuous effort"

**4th Clue (Additional Hint):**
- "No walking breaks allowed during the entire distance"
- "Maintain running pace throughout all 5 kilometers"

**5th Clue (Final Hint):**
- "The challenge is completing the full 5km run in one go"
- "Start running and don't stop until you've covered 5km"

### Example Task: "Complete 3 sets of 10 pull-ups"

**1st Clue (Cryptic):**
- "Upper body strength demonstration"
- "Pull yourself up, again and again"
- "Gravity-defying repetitions"

**2nd Clue (Category):**
- "Strength training focusing on upper body"
- "Resistance exercise targeting back and arms"
- "Bodyweight strength challenge"

**3rd Clue (Metrics):**
- "Complete 3 sets with 10 repetitions each"
- "Perform 10 pull-ups, rest, then repeat twice more"
- "Total of 30 pull-ups across 3 sets"

**4th Clue (Additional Hint):**
- "Each set must have exactly 10 pull-ups"
- "Rest between sets is allowed, but all 3 sets must be completed"

**5th Clue (Final Hint):**
- "The task requires 3 complete sets of 10 pull-ups each"
- "Full range of motion pull-ups, 10 per set, 3 sets total"

### Clue Generation Prompt Template

```
Generate a clue for a fitness task. The clue should:

1. If this is the 1st clue: Be very cryptic and not obviously point to the task
2. If this is the 2nd clue: Mention the specific category (e.g., strength training, cardio, social activity, flexibility, etc.)
3. If this is the 3rd clue: Mention specific metrics (time, distance, weight, number of reps)
4. If this is the 4th or 5th clue: Provide additional helpful hints without fully revealing the task

Task: {task_description}

Existing clues (do not duplicate or repeat these):
{existing_clues_list}

Clue number: {clue_number} (1-5)

Generate a single clue text that follows the progression rules above.
```
