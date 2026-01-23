# Product Requirements Document: Bingo Card Regeneration Feature

## Document Metadata
- **Title:** Bingo Card Regeneration Feature
- **Author:** Development Team
- **Date:** 2026-01-23
- **Status:** Draft
- **Version:** 1.0
- **Stakeholders:** Development Team, Product Owner
- **Related Documents:** 
  - `llm_bingo_generation_prd.md` (bingo generation implementation)
  - `hidden_gym_bingo.md` (main application PRD)
  - `activity_submission_prd.md` (activity submission feature)

---

## 1. Executive Summary

This feature enables users to regenerate their current month's bingo card directly from the homepage. When regenerated, a new bingo card with a fixed size of 4 elements (2x2 grid) is generated using the existing LLM-based generation service, and it replaces the current month's existing bingo card. This allows users to refresh their monthly challenges if they want different tasks, while maintaining the same month and user context.

**Key Metrics:**
- Regeneration success rate: >95%
- Regeneration response time: <30 seconds (matching existing generation service)
- User adoption: Track percentage of users who regenerate at least once per month
- Data integrity: 100% replacement accuracy (old card fully replaced, no duplicates)

---

## 2. Problem Statement

### 2.1 Current State
- Users receive a bingo card for the current month that is generated once and remains static
- If users want different challenges, they have no way to get a new set of tasks for the same month
- Users must wait until the next month to receive a new bingo card
- No mechanism exists to refresh or regenerate the current month's bingo card from the homepage
- The existing `/bingo/generate` endpoint exists but is not exposed to users on the homepage

### 2.2 User Impact
- **Affected Users:** All users of the Hidden Gym Bingo application
- **Impact Severity:** Medium - Enhances user flexibility and engagement
- **Frequency:** Occasional - Users may want to regenerate when they want different challenges or if they're not satisfied with current tasks

### 2.3 Business Impact
- Increases user engagement by allowing users to customize their monthly experience
- Provides flexibility that may improve user satisfaction and retention
- Enables users to explore different fitness challenges within the same month
- Potential increase in LLM API usage costs (mitigated by reasonable limits)

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
- Enable users to regenerate their current month's bingo card from the homepage
- Generate a new bingo card with exactly 4 elements (2x2 grid) using the existing LLM generation service
- Replace the existing current month's bingo card completely (old card is removed/overwritten)
- Provide clear visual feedback during regeneration process
- Maintain data integrity (no duplicate cards, proper replacement)

### 3.2 Success Metrics
- **Primary Metrics:**
  - Regeneration endpoint availability: 99.9% uptime
  - Regeneration success rate: >95% (successful generation and replacement)
  - Response time: <30 seconds (matching existing generation service performance)
  - Data integrity: 100% - no duplicate cards, old card properly replaced
- **Secondary Metrics:**
  - User adoption: Percentage of users who regenerate at least once per month
  - Average regenerations per user per month
  - User satisfaction with regenerated cards
- **Success Definition:** 
  Feature is successful when users can reliably regenerate their current month's bingo card from the homepage, receive a new 4-element card that replaces the old one, and the process completes within acceptable time limits with no data integrity issues.

### 3.3 Non-Goals
- Regenerating bingo cards for past months (only current month)
- Regenerating bingo cards for future months
- Allowing users to customize card size (fixed at 4 elements for regeneration)
- Preserving completed tasks or points from the old card (fresh start)
- Allowing users to preview the new card before replacing the old one
- Setting hard limits on regeneration frequency (initially unlimited, can be added later)
- Regeneration from pages other than homepage (initially)

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **Active Gym User:** Regularly works out and wants variety in challenges
- **Casual Fitness Enthusiast:** Engages occasionally and wants to explore different challenge types
- **Dissatisfied User:** Received tasks that don't match their preferences or capabilities

### 4.2 User Stories
- As a user, I want to regenerate my current month's bingo card from the homepage so that I can get different challenges
- As a user, I want the new bingo card to replace my old one so that I don't have duplicate cards
- As a user, I want to see visual feedback during regeneration so that I know the process is working
- As a user, I want the regeneration to complete quickly so that I can start using my new card
- As a user, I want a fresh start with the new card (no completed tasks) so that I can work toward completing all new tasks

### 4.3 Key Use Cases

1. **Use Case 1: Successful Regeneration**
   - Scenario: User wants different challenges for the current month
   - Steps:
     1. User navigates to homepage and views current month's bingo card
     2. User clicks "Regenerate Bingo" button
     3. System shows loading/processing indicator
     4. System generates new 4-element bingo card using LLM
     5. System replaces old card in database
     6. System displays new bingo card on homepage
     7. User sees new challenges with all tasks uncompleted
   - Expected Result: New bingo card replaces old one, user can see new challenges immediately

2. **Use Case 2: Regeneration During Processing**
   - Scenario: User clicks regenerate button while previous regeneration is still processing
   - Steps:
     1. User clicks "Regenerate Bingo" button
     2. System shows loading indicator and disables button
     3. User attempts to click button again (should be disabled)
     4. System completes regeneration
     5. Button re-enables after completion
   - Expected Result: Only one regeneration process runs at a time, button is disabled during processing

3. **Use Case 3: Regeneration Failure Handling**
   - Scenario: LLM generation fails or times out
   - Steps:
     1. User clicks "Regenerate Bingo" button
     2. System attempts generation
     3. Generation fails (timeout, API error, etc.)
     4. System displays error message to user
     5. Old bingo card remains unchanged and visible
   - Expected Result: User sees error message, old card is preserved, user can retry

---

## 5. Technical Requirements

### 5.1 Backend Requirements

#### 5.1.1 New API Endpoint
- **Endpoint:** `POST /api/users/{user_id}/bingo/{month}/regenerate`
- **Description:** Regenerates the current month's bingo card with 4 elements and replaces the existing card
- **Request:**
  - Path parameters:
    - `user_id`: User identifier (string)
    - `month`: Month in YYYY-MM format (string)
  - Body: None (uses current month from path)
- **Response:**
  - Success (200): Returns new `BingoCard` object
  - Error (400): Invalid month format or invalid user
  - Error (404): User not found
  - Error (500): Generation failed
  - Error (503): Generation timeout

#### 5.1.2 Implementation Details
- Use existing `BingoGenerationService.generate_bingo_card()` method
- Set `card_size` to 4 (fixed for regeneration)
- Use current month from request path
- Use user_id from request path
- **Replacement Logic:**
  - Find existing bingo card for user_id and month
  - If exists: Delete old card OR update it with new data (prefer update to preserve card_id if possible, but deletion is acceptable)
  - Generate new card using LLM service
  - Save new card to database
  - Return new card
- **Error Handling:**
  - If generation fails, preserve old card
  - Return appropriate HTTP error codes
  - Log errors for debugging

#### 5.1.3 Database Operations
- Query existing card: `db.bingo_cards.find_one({"user_id": user_id, "month": month})`
- Delete old card: `db.bingo_cards.delete_one({"user_id": user_id, "month": month})` OR
- Update old card: Replace all fields with new card data (if preserving card_id)
- Insert new card: `db.bingo_cards.insert_one(card_dict)` (if using deletion approach)

### 5.2 Frontend Requirements

#### 5.2.1 UI Components
- **Regenerate Button:**
  - Location: Homepage, within or near the bingo card container
  - Label: "Regenerate Bingo" or "Get New Challenges"
  - Styling: Prominent but not overwhelming, matches existing design system
  - States:
    - Default: Enabled, clickable
    - Loading: Disabled, shows loading spinner/text
    - Error: Shows error message (temporary, then returns to default)

#### 5.2.2 User Experience Flow
1. User views current bingo card on homepage
2. User clicks "Regenerate Bingo" button
3. Button shows loading state (disabled, spinner, "Generating..." text)
4. Frontend calls `POST /api/users/{user_id}/bingo/{month}/regenerate`
5. On success:
   - Update bingo card display with new card data
   - Show success message (optional, brief)
   - Re-enable button
6. On error:
   - Show error message to user
   - Keep old bingo card displayed
   - Re-enable button

#### 5.2.3 JavaScript Implementation
- Add regenerate function to `bingo.js`
- Function should:
  - Get current month (already available as `CURRENT_MONTH`)
  - Get user_id (already available as `HARDCODED_USER_ID`)
  - Call regenerate endpoint
  - Handle loading states
  - Update UI with new card or error message
  - Call `displayBingoCard()` with new card data on success

### 5.3 Integration Points
- **Existing Services:**
  - `BingoGenerationService`: Reuse existing generation logic
  - `TaskGenerationRequest`: Use with `card_size=4` fixed
  - Database: Use existing `bingo_cards` collection
- **Existing Models:**
  - `BingoCard`: Return type for new endpoint
  - `BingoSquare`: Part of BingoCard structure

---

## 6. User Interface Design

### 6.1 Button Placement
- **Option A (Recommended):** Place button below the bingo card, in the `bingo-actions` section alongside "Submit Activity" button
- **Option B:** Place button above the bingo card, near the "Your Bingo Card" heading
- **Option C:** Place button as a small icon/button within the bingo card container header

### 6.2 Button Styling
- Match existing button styles (similar to "Submit Activity" button)
- Use secondary/tertiary color to differentiate from primary actions
- Include icon (optional): Refresh/reload icon
- Hover state: Slight color change or scale effect

### 6.3 Loading State
- Disable button during regeneration
- Show spinner icon or loading text
- Optionally dim the bingo card area to indicate processing
- Display "Generating new challenges..." message

### 6.4 Error State
- Show error message in a visible location (above card, below button, or as toast)
- Error message: "Failed to regenerate bingo card. Please try again."
- Error message auto-dismisses after 5 seconds or on user action
- Keep old bingo card visible

### 6.5 Success State (Optional)
- Brief success message: "New bingo card generated!" (auto-dismiss after 2-3 seconds)
- Smooth transition when new card appears (fade-in effect)

---

## 7. Data Model & Storage

### 7.1 Database Schema
- No schema changes required
- Uses existing `bingo_cards` collection structure
- New cards follow same structure as existing cards

### 7.2 Data Replacement Strategy
- **Approach:** Delete old card, insert new card
  - Pros: Clean separation, no risk of partial updates
  - Cons: Loses card_id reference (if that matters)
- **Alternative Approach:** Update existing card document
  - Pros: Preserves card_id, maintains referential integrity if other collections reference it
  - Cons: More complex update logic
- **Recommendation:** Use deletion + insertion approach for simplicity, unless card_id is referenced elsewhere

### 7.3 Data Integrity
- Ensure only one card exists per user_id + month combination
- Use database unique index on (user_id, month) if not already present
- Handle race conditions (multiple simultaneous regenerations) - use database transactions or locking if needed

---

## 8. Error Handling & Edge Cases

### 8.1 Error Scenarios
1. **LLM Generation Failure:**
   - Timeout: Return 503, preserve old card
   - API Error: Return 500, preserve old card, log error
   - Invalid Response: Return 500, preserve old card, log error

2. **Database Errors:**
   - Connection failure: Return 500, preserve old card
   - Write failure: Return 500, preserve old card, log error

3. **Invalid Requests:**
   - Invalid month format: Return 400
   - Invalid user_id: Return 404
   - Month is not current month: Return 400 (only allow current month regeneration)

### 8.2 Edge Cases
1. **No Existing Card:**
   - If no card exists for current month, create new one (same as normal generation)
   - This is acceptable behavior

2. **Concurrent Regenerations:**
   - User clicks button multiple times rapidly
   - Solution: Disable button during processing, ignore duplicate requests

3. **Network Interruption:**
   - Request fails mid-generation
   - Solution: Preserve old card, show error, allow retry

4. **Partial Completion:**
   - Generation succeeds but database write fails
   - Solution: Don't update UI, show error, old card remains

---

## 9. Security & Privacy

### 9.1 Authorization
- Verify user_id matches authenticated user (when authentication is implemented)
- For now, validate against HARDCODED_USER_ID
- Prevent users from regenerating other users' cards

### 9.2 Rate Limiting (Future Consideration)
- Consider rate limiting to prevent abuse
- Suggested limit: 5 regenerations per hour per user (can be adjusted)
- Not required for initial implementation but should be considered

### 9.3 Data Privacy
- No sensitive data exposure
- Regeneration only affects user's own bingo card
- Old card data is deleted (no retention of old cards)

---

## 10. Performance Considerations

### 10.1 Response Time
- Target: <30 seconds (matching existing generation service)
- LLM generation is the primary bottleneck
- Database operations should be <1 second

### 10.2 Caching
- No caching required for regeneration endpoint
- Frontend may cache user_id and current month (already done)

### 10.3 Scalability
- Regeneration is user-initiated, so load is distributed
- LLM API rate limits should be monitored
- Database should handle concurrent regenerations (one per user)

---

## 11. Testing Requirements

### 11.1 Unit Tests
- Test regeneration endpoint with valid request
- Test regeneration endpoint with invalid month format
- Test regeneration endpoint with invalid user_id
- Test database replacement logic (old card deleted, new card inserted)
- Test error handling for LLM failures
- Test error handling for database failures

### 11.2 Integration Tests
- Test full regeneration flow: button click → API call → database update → UI update
- Test regeneration with existing card (replacement)
- Test regeneration without existing card (creation)
- Test concurrent regeneration attempts (button disabled)
- Test error scenarios end-to-end

### 11.3 Manual Testing
- Verify UI/UX flow is smooth
- Verify loading states are clear
- Verify error messages are helpful
- Verify new card displays correctly
- Verify old card is completely replaced

---

## 12. Implementation Plan

### 12.1 Phase 1: Backend Implementation
1. Create new endpoint `POST /api/users/{user_id}/bingo/{month}/regenerate` in `bingo.py`
2. Implement replacement logic (delete old, generate new, insert new)
3. Add error handling
4. Write unit tests
5. Test endpoint independently

### 12.2 Phase 2: Frontend Implementation
1. Add "Regenerate Bingo" button to `index.html`
2. Add regenerate function to `bingo.js`
3. Implement loading states
4. Implement error handling
5. Test UI flow

### 12.3 Phase 3: Integration & Testing
1. End-to-end testing
2. Error scenario testing
3. Performance testing
4. UI/UX review
5. Documentation updates

### 12.4 Phase 4: Deployment
1. Deploy backend changes
2. Deploy frontend changes
3. Monitor for errors
4. Gather user feedback

---

## 13. Future Enhancements (Out of Scope)

- Allow regeneration for past months (with confirmation)
- Preview new card before replacing old one
- Preserve completed tasks/points option
- Regeneration limits/quotas per month
- Regeneration history/audit log
- Undo regeneration (restore previous card)
- Custom card size selection for regeneration
- Regeneration from other pages (submit page, etc.)

---

## 14. Dependencies

### 14.1 Existing Dependencies
- `BingoGenerationService`: Required for card generation
- LLM API (Google Gemini): Required for task generation
- MongoDB: Required for card storage
- FastAPI: Required for API endpoint

### 14.2 New Dependencies
- None (uses existing infrastructure)

---

## 15. Risks & Mitigations

### 15.1 Technical Risks
- **Risk:** LLM generation timeout or failure
  - **Mitigation:** Proper error handling, preserve old card, allow retry
- **Risk:** Database race conditions
  - **Mitigation:** Use database transactions or unique constraints
- **Risk:** Increased LLM API costs
  - **Mitigation:** Monitor usage, consider rate limiting if needed

### 15.2 User Experience Risks
- **Risk:** Users regenerate too frequently, losing progress
  - **Mitigation:** Clear messaging that regeneration resets progress, consider confirmation dialog
- **Risk:** Regeneration takes too long, users think it's broken
  - **Mitigation:** Clear loading indicators, set expectations (30 second timeout)

---

## 16. Acceptance Criteria

The feature is considered complete when:

1. ✅ Users can click a "Regenerate Bingo" button on the homepage
2. ✅ Clicking the button generates a new 4-element bingo card for the current month
3. ✅ The new card replaces the old card completely (old card is removed)
4. ✅ The new card is displayed on the homepage immediately after generation
5. ✅ All tasks in the new card start as uncompleted
6. ✅ Loading states are shown during regeneration
7. ✅ Error messages are displayed if regeneration fails
8. ✅ Old card is preserved if regeneration fails
9. ✅ Button is disabled during regeneration to prevent duplicate requests
10. ✅ Regeneration completes within 30 seconds in normal conditions
11. ✅ Only the current month's card can be regenerated
12. ✅ Unit tests pass for backend endpoint
13. ✅ Integration tests pass for full flow

---

## Appendix A: API Specification

### POST /api/users/{user_id}/bingo/{month}/regenerate

**Description:** Regenerates the current month's bingo card with 4 elements and replaces the existing card.

**Path Parameters:**
- `user_id` (string, required): User identifier
- `month` (string, required): Month in YYYY-MM format (must be current month)

**Request Body:** None

**Response:**
- **200 OK:** Returns new `BingoCard` object
  ```json
  {
    "card_id": "string",
    "user_id": "string",
    "month": "YYYY-MM",
    "squares": [...],
    "total_points": 0,
    "summary": "string",
    "created_at": "ISO datetime",
    "generated_at": "ISO datetime",
    "generation_metadata": {...}
  }
  ```
- **400 Bad Request:** Invalid month format or month is not current month
- **404 Not Found:** User not found
- **500 Internal Server Error:** Generation failed
- **503 Service Unavailable:** Generation timeout

---

## Appendix B: UI Mockup Description

**Homepage Layout:**
```
┌─────────────────────────────────────┐
│  Hidden Gym Bingo                   │
│  Welcome, Gym Bro!                  │
├─────────────────────────────────────┤
│  Your Bingo Card                    │
│  ┌─────┐  ┌─────┐                   │
│  │ #1  │  │ #2  │                   │
│  │Clue │  │Clue │                   │
│  │10pts│  │10pts│                   │
│  └─────┘  └─────┘                   │
│  ┌─────┐  ┌─────┐                   │
│  │ #3  │  │ #4  │                   │
│  │Clue │  │Clue │                   │
│  │10pts│  │10pts│                   │
│  └─────┘  └─────┘                   │
│                                     │
│  Total Points: 0                    │
│                                     │
│  [Regenerate Bingo] [Submit Activity →]│
└─────────────────────────────────────┘
```

**Loading State:**
- Button shows: "[⏳ Generating...]" (disabled)
- Optional: Bingo card area dimmed slightly

**Error State:**
- Error message appears above or below button: "Failed to regenerate bingo card. Please try again."
- Button returns to normal state

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-23 | Development Team | Initial draft |
