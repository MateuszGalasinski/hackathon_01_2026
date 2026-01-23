# Product Requirements Document: Sport Profile & Exploration Rate Feature

## Document Metadata
- **Title:** Sport Profile & Exploration Rate Feature
- **Author:** Development Team
- **Date:** 2026-01-23
- **Status:** Draft
- **Version:** 1.0
- **Stakeholders:** Development Team, Product Owner
- **Related Documents:** 
  - `llm_bingo_generation_prd.md` (bingo generation implementation)
  - `bingo_regeneration_prd.md` (bingo regeneration feature)
  - `hidden_gym_bingo.md` (main application PRD)

---

## 1. Executive Summary

This feature enables users to create and manage a personal sport profile that describes their typical fitness activities and preferences. The profile includes a text description (max 400 characters) and an exploration rate parameter (0-100%) that controls how different from their usual activities the generated bingo cards should be. The profile information is integrated into the bingo card generation process, allowing the LLM to create more personalized and relevant challenges. Users can access and edit their profile through a dedicated "/profile" page accessible from the homepage.

**Key Metrics:**
- Profile creation rate: Track percentage of users who create a profile
- Profile update frequency: Track how often users update their profile
- Exploration rate distribution: Track average exploration rate values
- Generation personalization: Measure how profile affects card generation quality

---

## 2. Problem Statement

### 2.1 Current State
- Bingo cards are generated without specific knowledge of user's typical fitness activities
- Users cannot provide context about their regular workout routines or sport preferences
- All bingo cards are generated with the same level of variety/diversity
- No mechanism exists for users to influence how different from their usual activities the challenges should be
- Users have no dedicated space to manage their personal fitness preferences

### 2.2 User Impact
- **Affected Users:** All users of the Hidden Gym Bingo application
- **Impact Severity:** High - Enables personalized experience and user control over challenge variety
- **Frequency:** Ongoing - Profile affects all future bingo card generations

### 2.3 Business Impact
- Increases personalization and relevance of generated challenges
- Improves user engagement by allowing users to align challenges with their preferences
- Provides flexibility for users who want to explore new activities vs. stick to familiar ones
- Enhances user satisfaction through greater control over their experience

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
- Enable users to create and edit a sport profile describing their typical fitness activities
- Provide a dedicated profile page at "/profile" path accessible from homepage
- Integrate profile description into bingo card generation prompts
- Implement exploration rate parameter (0-100%) that controls challenge variety
- Ensure exploration rate correctly influences the distribution of related vs. unrelated tasks in generated cards
- Enforce 400-character limit on profile description
- Provide intuitive UI for profile management

### 3.2 Success Metrics
- **Primary Metrics:**
  - Profile page availability: 99.9% uptime
  - Profile creation success rate: >95%
  - Profile update success rate: >95%
  - Profile data correctly included in generation prompts: 100%
  - Exploration rate correctly applied to card generation: 100%
- **Secondary Metrics:**
  - User adoption: Percentage of users who create a profile within first month
  - Profile completion rate: Percentage of users who fill in description
  - Average exploration rate value
  - User satisfaction with personalized cards
- **Success Definition:** 
  Feature is successful when users can reliably create and edit their sport profile, the profile information is correctly integrated into bingo generation, and the exploration rate parameter accurately controls the variety of challenges in generated cards.

### 3.3 Non-Goals
- Multiple profile versions or profiles for different contexts
- Profile validation against actual activity history (initially)
- Automatic profile generation from activity history (initially)
- Profile sharing or social features
- Profile templates or suggestions
- Profile history or versioning

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **Regular Runner:** Primarily does running/jogging and wants most challenges related to running
- **Gym Enthusiast:** Does various gym activities and wants balanced variety
- **Explorer:** Wants to try new activities and prefers high exploration rate
- **Focused Athlete:** Wants to stay within their sport domain with low exploration rate

### 4.2 User Stories
- As a user, I want to describe my typical fitness activities so that bingo cards are more relevant to me
- As a user, I want to access my profile from the homepage so that I can easily manage my preferences
- As a user, I want to edit my profile description so that I can update it as my activities change
- As a user, I want to set an exploration rate so that I can control how different from my usual activities the challenges should be
- As a user, I want my profile to influence bingo generation so that cards are personalized to my preferences
- As a user, I want a character limit on my description so that I provide concise, focused information

### 4.3 Key Use Cases

1. **Use Case 1: Create Initial Profile**
   - Scenario: New user wants to set up their sport profile
   - Steps:
     1. User navigates to homepage
     2. User clicks "Profile" button
     3. System navigates to "/profile" page
     4. User enters sport profile description (e.g., "I do jogging in the morning, usually 5-10km runs")
     5. User sets exploration rate (e.g., 25%)
     6. User clicks "Save Profile"
     7. System saves profile and shows success message
   - Expected Result: Profile is saved, user can see their saved description and exploration rate

2. **Use Case 2: Edit Existing Profile**
   - Scenario: User wants to update their profile description or exploration rate
   - Steps:
     1. User navigates to "/profile" page
     2. System displays current profile description and exploration rate
     3. User edits description or changes exploration rate
     4. User clicks "Save Profile"
     5. System updates profile and shows success message
   - Expected Result: Updated profile is saved, changes are reflected immediately

3. **Use Case 3: Profile Influences Bingo Generation**
   - Scenario: User with profile generates a new bingo card
   - Steps:
     1. User has profile: "I do jogging in the morning, usually 5-10km runs" with 25% exploration rate
     2. User generates or regenerates bingo card (4 cards total)
     3. System includes profile in generation prompt
     4. System instructs LLM: 75% of cards (3 out of 4) should be related to running, 25% (1 out of 4) should be different
     5. System generates card with appropriate distribution
   - Expected Result: Generated card has 3 running-related tasks and 1 unrelated task

4. **Use Case 4: Character Limit Enforcement**
   - Scenario: User tries to enter description longer than 400 characters
   - Steps:
     1. User navigates to "/profile" page
     2. User enters description longer than 400 characters
     3. System shows character count (e.g., "450/400 characters")
     4. System disables "Save Profile" button or shows validation error
     5. User shortens description to 400 characters or less
     6. System enables save button
   - Expected Result: User cannot save description exceeding 400 characters

---

## 5. Technical Requirements

### 5.1 Backend Requirements

#### 5.1.1 Data Model Updates

**Extended User Model:**
```python
class User(BaseModel):
    user_id: str
    username: str
    fitness_preferences: dict = Field(default_factory=dict)
    sport_profile: Optional[str] = None  # Max 400 characters
    exploration_rate: float = Field(default=50.0, ge=0.0, le=100.0)  # 0-100%
    total_points: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
```

**Database Schema Updates:**
- Add `sport_profile` field to `users` collection (string, max 400 characters, optional)
- Add `exploration_rate` field to `users` collection (float, 0-100, default 50.0)
- Add `updated_at` field to `users` collection (datetime, optional)

#### 5.1.2 New API Endpoints

**GET /api/users/{user_id}/profile**
- **Description:** Retrieve user's sport profile and exploration rate
- **Request:**
  - Path parameters:
    - `user_id`: User identifier (string)
- **Response:**
  - Success (200): Returns profile data
    ```json
    {
      "user_id": "string",
      "sport_profile": "string or null",
      "exploration_rate": 50.0
    }
    ```
  - Error (404): User not found

**PUT /api/users/{user_id}/profile**
- **Description:** Update user's sport profile and/or exploration rate
- **Request:**
  - Path parameters:
    - `user_id`: User identifier (string)
  - Body:
    ```json
    {
      "sport_profile": "string (max 400 characters, optional)",
      "exploration_rate": 50.0 (0-100, optional)
    }
    ```
- **Response:**
  - Success (200): Returns updated profile data
  - Error (400): Invalid data (e.g., description too long, exploration rate out of range)
  - Error (404): User not found
  - Error (500): Update failed

#### 5.1.3 Bingo Generation Integration

**Update TaskGenerationRequest:**
```python
class TaskGenerationRequest(BaseModel):
    user_id: str
    month: str
    card_size: int = 5
    user_profile: Optional[Dict] = None
    sport_profile: Optional[str] = None  # New field
    exploration_rate: float = 50.0  # New field (0-100)
```

**Update BingoGenerationService._build_prompt():**
- Include sport profile description in user context if provided
- Add exploration rate instructions to prompt
- Calculate number of related vs. unrelated tasks based on exploration rate
- Format: If exploration_rate is X%, then (100-X)% of tasks should be related to sport profile, X% should be different

**Prompt Enhancement:**
The system prompt should include:
```
=== EXPLORATION RATE ===
The user has set an exploration rate of {exploration_rate}%.
This means:
- {related_percentage}% of tasks ({related_count} out of {total_count}) should be closely related to the user's sport profile: "{sport_profile}"
- {exploration_rate}% of tasks ({exploration_count} out of {total_count}) should be different/unrelated to the user's typical activities

Related tasks should align with the user's described activities (e.g., if user does "jogging in the morning", related tasks could be running, cardio, endurance activities).
Unrelated tasks should explore different fitness domains (e.g., if user does running, unrelated tasks could be strength training, yoga, swimming, etc.).
```

**Calculation Logic:**
```python
total_tasks = card_size * card_size
related_percentage = 100.0 - exploration_rate
related_count = round((related_percentage / 100.0) * total_tasks)
exploration_count = total_tasks - related_count
```

**Example:**
- User profile: "I do jogging in the morning"
- Exploration rate: 25%
- Card size: 2x2 (4 tasks total)
- Calculation:
  - related_percentage = 100 - 25 = 75%
  - related_count = round(0.75 * 4) = 3 tasks
  - exploration_count = 4 - 3 = 1 task
- Result: 3 tasks related to running/jogging, 1 task different (e.g., strength training, yoga, swimming)

#### 5.1.4 Profile Service

Create new service: `app/services/user_profile.py`
```python
class UserProfileService:
    async def get_profile(self, user_id: str) -> Dict
    async def update_profile(self, user_id: str, sport_profile: Optional[str], exploration_rate: Optional[float]) -> Dict
    def validate_profile(self, sport_profile: Optional[str], exploration_rate: Optional[float]) -> None
```

### 5.2 Frontend Requirements

#### 5.2.1 New Profile Page

**File:** `frontend/profile.html`
- Create new HTML page at `/profile` route
- Include form for sport profile description (textarea)
- Include slider or input for exploration rate (0-100%)
- Include character counter for description (showing "X/400 characters")
- Include "Save Profile" button
- Include navigation back to homepage
- Display current profile values when page loads

#### 5.2.2 Homepage Updates

**File:** `frontend/index.html`
- Add "Profile" button/link in header or navigation area
- Button should link to "/profile" page
- Style should match existing navigation buttons

#### 5.2.3 JavaScript Implementation

**New File:** `frontend/js/profile.js`
- Function to load current profile: `loadProfile(user_id)`
- Function to save profile: `saveProfile(user_id, sport_profile, exploration_rate)`
- Function to update character counter: `updateCharacterCount(text)`
- Function to validate form: `validateProfileForm()`
- Event handlers for form submission and input changes

**Update:** `frontend/js/bingo.js` (if needed)
- Ensure profile data is fetched when generating cards (if not already handled by backend)

#### 5.2.4 Routing

**Backend:** Add route for serving profile.html
- Ensure FastAPI serves `profile.html` at `/profile` path
- Similar to how `index.html` and `submit.html` are served

### 5.3 Integration Points
- **Existing Services:**
  - `BingoGenerationService`: Updated to accept and use sport profile and exploration rate
  - Database: Extended `users` collection with new fields
- **Existing Models:**
  - `User`: Extended with `sport_profile` and `exploration_rate` fields
  - `TaskGenerationRequest`: Extended with new fields

---

## 6. User Interface Design

### 6.1 Profile Page Layout

**Page Structure:**
```
┌─────────────────────────────────────┐
│  Hidden Gym Bingo                   │
│  Profile Settings                   │
├─────────────────────────────────────┤
│                                     │
│  Sport Profile                      │
│  ┌───────────────────────────────┐ │
│  │ [Textarea for description]    │ │
│  │                                │ │
│  │                                │ │
│  └───────────────────────────────┘ │
│  Characters: 0/400                  │
│                                     │
│  Exploration Rate                   │
│  ┌───────────────────────────────┐ │
│  │ [Slider: 0% ────●──── 100%]  │ │
│  │ Current: 50%                  │ │
│  └───────────────────────────────┘ │
│  Description: Controls how different│
│  from your usual activities the    │
│  bingo cards should be.            │
│                                     │
│  [Save Profile]  [← Back to Home]  │
│                                     │
└─────────────────────────────────────┘
```

### 6.2 Form Elements

**Sport Profile Textarea:**
- Multi-line text input
- Placeholder: "Describe your typical fitness activities (e.g., 'I do jogging in the morning, usually 5-10km runs')"
- Character counter below textarea: "X/400 characters"
- Counter turns red when approaching/exceeding limit
- Auto-resize or fixed height with scroll

**Exploration Rate Slider:**
- Range input (0-100)
- Visual slider with current value displayed
- Optional: Show percentage label that updates as user drags
- Helper text explaining what the rate means
- Example: "25% means 1 out of 4 cards will be different from your usual activities"

**Save Button:**
- Primary action button
- Disabled when form is invalid (description > 400 chars)
- Shows loading state during save
- Shows success message after save

**Navigation:**
- "Back to Home" link/button to return to homepage
- Consistent with existing navigation patterns

### 6.3 Homepage Integration

**Profile Button Placement:**
- Option A (Recommended): Add to header alongside user info
- Option B: Add to navigation area with "Submit Activity" button
- Option C: Add as icon in top-right corner

**Button Styling:**
- Match existing button styles
- Label: "Profile" or "My Profile"
- Optional icon: User icon or settings icon

### 6.4 Visual States

**Empty Profile:**
- Textarea is empty
- Exploration rate shows default (50%)
- Save button enabled (empty profile is valid)

**Existing Profile:**
- Textarea pre-filled with current description
- Slider set to current exploration rate
- Character counter shows current count

**Validation States:**
- Character limit exceeded: Counter turns red, save button disabled
- Valid input: Counter normal color, save button enabled

**Loading State:**
- Save button shows spinner or "Saving..." text
- Form inputs disabled during save

**Success State:**
- Brief success message: "Profile saved successfully!" (auto-dismiss after 2-3 seconds)
- Form remains editable for further changes

**Error State:**
- Error message displayed: "Failed to save profile. Please try again."
- Form remains editable, user can retry

---

## 7. Data Model & Storage

### 7.1 Database Schema

**Users Collection Update:**
```json
{
  "_id": ObjectId,
  "user_id": "string",
  "username": "string",
  "fitness_preferences": {},
  "sport_profile": "string or null",  // Max 400 characters
  "exploration_rate": 50.0,  // Float, 0-100, default 50.0
  "total_points": 0,
  "created_at": ISODate,
  "updated_at": ISODate or null
}
```

**Indexes:**
- Existing index on `user_id` (unique)
- No additional indexes required for new fields (user_id is sufficient for lookups)

### 7.2 Data Validation

**Backend Validation:**
- `sport_profile`: Optional string, max 400 characters, trim whitespace
- `exploration_rate`: Float, must be between 0.0 and 100.0 (inclusive)
- Both fields can be updated independently (partial updates allowed)

**Frontend Validation:**
- Real-time character count for description
- Disable save button if description exceeds 400 characters
- Validate exploration rate is within 0-100 range
- Trim whitespace before submission

### 7.3 Data Migration

**Existing Users:**
- Existing users without profile: `sport_profile = null`, `exploration_rate = 50.0` (default)
- No migration script required - defaults applied on read if missing
- Or: One-time migration to set default exploration_rate for existing users

### 7.4 Data Integrity

- Profile updates are atomic (single document update)
- No referential integrity concerns (profile is self-contained in user document)
- Profile changes affect only future bingo card generations (not existing cards)

---

## 8. Error Handling & Edge Cases

### 8.1 Error Scenarios

1. **Profile Save Failure:**
   - Database connection error: Return 500, show error message, allow retry
   - Validation error: Return 400, show specific error (e.g., "Description too long")
   - User not found: Return 404, show error message

2. **Profile Load Failure:**
   - User not found: Return 404, show error message
   - Database error: Return 500, show error message, allow retry

3. **Invalid Input:**
   - Description > 400 characters: Frontend prevents submission, backend validates and returns 400
   - Exploration rate < 0 or > 100: Frontend prevents invalid input, backend validates and returns 400
   - Non-numeric exploration rate: Frontend prevents, backend validates and returns 400

### 8.2 Edge Cases

1. **Empty Profile:**
   - User has no sport_profile set: `sport_profile = null` in generation prompt
   - Generation should proceed normally without profile context
   - Exploration rate still applies (but "related" tasks have no baseline to relate to)

2. **Profile with No Description:**
   - User sets exploration rate but no description: Valid state
   - Generation uses default behavior (exploration rate may have limited effect without profile context)

3. **Concurrent Profile Updates:**
   - User updates profile from multiple tabs: Last write wins
   - Consider optimistic locking if needed (not required for initial implementation)

4. **Profile Deletion:**
   - User clears description: Set to `null`, valid state
   - User sets exploration rate to 0: All tasks should be related (if profile exists) or default behavior

5. **Bingo Generation Without Profile:**
   - User generates card before creating profile: Normal generation without profile context
   - User creates profile after card generation: Existing cards unchanged, new cards use profile

6. **Exploration Rate Edge Values:**
   - 0%: All tasks should be related to profile (if profile exists)
   - 100%: All tasks should be different from profile (if profile exists)
   - 50%: Balanced mix (default)

7. **Profile in Generation Prompt:**
   - Very long profile (400 chars): Ensure it fits in prompt without truncation
   - Special characters: Sanitize to prevent prompt injection (already handled in existing code)
   - Empty profile: Don't include profile section in prompt

---

## 9. Security & Privacy

### 9.1 Authorization
- Verify user_id matches authenticated user (when authentication is implemented)
- For now, validate against HARDCODED_USER_ID
- Prevent users from accessing or modifying other users' profiles

### 9.2 Input Sanitization
- Sanitize sport_profile text to prevent prompt injection (reuse existing `_sanitize_user_input` method)
- Validate exploration_rate is numeric and within range
- Trim whitespace from sport_profile
- Limit sport_profile to 400 characters (enforced on both frontend and backend)

### 9.3 Data Privacy
- Sport profile is user's personal information
- Profile data stored in user's own document
- Profile data only used for bingo generation (not shared with other users)
- No sensitive data exposure in API responses (only user's own data)

### 9.4 Prompt Injection Prevention
- Reuse existing sanitization logic from `BingoGenerationService._sanitize_user_input()`
- Remove potential injection patterns (quotes, newlines, etc.)
- Limit profile length to prevent overly long prompts

---

## 10. Performance Considerations

### 10.1 Response Time
- Profile load: <100ms (simple database query by user_id)
- Profile save: <200ms (single document update)
- Profile data included in generation: No additional overhead (data already fetched)

### 10.2 Caching
- Profile data can be cached on frontend after load
- Profile updates invalidate cache
- No server-side caching required (profile changes infrequently)

### 10.3 Scalability
- Profile operations are user-specific, so load is distributed
- Database operations are simple (single document read/write)
- No complex queries or aggregations required

---

## 11. Testing Requirements

### 11.1 Unit Tests

**Backend:**
- Test profile retrieval with valid user_id
- Test profile retrieval with invalid user_id (404)
- Test profile update with valid data
- Test profile update with description > 400 characters (400 error)
- Test profile update with exploration_rate out of range (400 error)
- Test profile update with null values (clearing profile)
- Test profile validation logic
- Test prompt building with sport profile included
- Test prompt building without sport profile
- Test exploration rate calculation (related_count vs. exploration_count)
- Test exploration rate edge cases (0%, 50%, 100%)

**Frontend:**
- Test character counter updates correctly
- Test save button disabled when description too long
- Test form validation
- Test profile load and display
- Test profile save success flow
- Test error handling and display

### 11.2 Integration Tests
- Test full profile creation flow: page load → enter data → save → verify saved
- Test profile update flow: load existing → modify → save → verify updated
- Test profile integration with bingo generation: create profile → generate card → verify prompt includes profile
- Test exploration rate effect: set different rates → generate cards → verify task distribution
- Test profile with bingo regeneration: update profile → regenerate → verify new card uses updated profile

### 11.3 Manual Testing
- Verify UI/UX flow is intuitive
- Verify character counter works correctly
- Verify exploration rate slider is responsive
- Verify profile data persists after page refresh
- Verify profile affects generated cards appropriately
- Verify error messages are clear and helpful
- Test on different screen sizes (responsive design)

---

## 12. Implementation Plan

### 12.1 Phase 1: Backend Data Model & API
1. Update `User` model in `app/domain/models.py`:
   - Add `sport_profile: Optional[str]` field
   - Add `exploration_rate: float` field with validation
   - Add `updated_at: Optional[datetime]` field
2. Create `UserProfileService` in `app/services/user_profile.py`:
   - Implement `get_profile()` method
   - Implement `update_profile()` method
   - Implement validation logic
3. Create profile endpoints in new file `app/api/endpoints/profile.py`:
   - `GET /api/users/{user_id}/profile`
   - `PUT /api/users/{user_id}/profile`
4. Register profile router in `app/main.py`
5. Write unit tests for profile service and endpoints
6. Test endpoints independently

### 12.2 Phase 2: Bingo Generation Integration
1. Update `TaskGenerationRequest` model:
   - Add `sport_profile: Optional[str]` field
   - Add `exploration_rate: float` field
2. Update `BingoGenerationService._build_prompt()`:
   - Fetch user profile when building request
   - Include sport profile in user context
   - Add exploration rate instructions to prompt
   - Calculate related vs. exploration task counts
3. Update bingo generation endpoints to fetch and pass profile data:
   - Update `POST /api/users/{user_id}/bingo/{month}/generate`
   - Update `POST /api/users/{user_id}/bingo/{month}/regenerate`
4. Write unit tests for prompt building with profile
5. Test generation with various exploration rates

### 12.3 Phase 3: Frontend Implementation
1. Create `frontend/profile.html`:
   - Add form structure
   - Add textarea for sport profile
   - Add slider/input for exploration rate
   - Add character counter
   - Add save button and navigation
2. Create `frontend/js/profile.js`:
   - Implement profile loading
   - Implement profile saving
   - Implement character counter
   - Implement form validation
   - Add error handling
3. Update `frontend/index.html`:
   - Add "Profile" button/link
4. Update backend to serve `profile.html` at `/profile` route
5. Test UI flow end-to-end

### 12.4 Phase 4: Integration & Testing
1. End-to-end testing:
   - Create profile → generate card → verify personalization
   - Update profile → regenerate card → verify changes
   - Test various exploration rates
2. Error scenario testing
3. UI/UX review
4. Performance testing
5. Documentation updates

### 12.5 Phase 5: Deployment
1. Deploy backend changes
2. Deploy frontend changes
3. Monitor for errors
4. Gather user feedback
5. Iterate based on feedback

---

## 13. Future Enhancements (Out of Scope)

- Multiple profile versions (e.g., "summer profile" vs. "winter profile")
- Profile templates or suggestions based on common activities
- Automatic profile generation from activity history analysis
- Profile sharing with other users
- Profile validation against submitted activities
- Profile insights/analytics (e.g., "Your profile suggests you prefer cardio")
- Profile history/versioning (track changes over time)
- Profile import/export
- Profile recommendations based on completed bingo cards
- Advanced exploration settings (e.g., specific categories to explore)

---

## 14. Dependencies

### 14.1 Existing Dependencies
- `BingoGenerationService`: Required for integrating profile into generation
- LLM API (Google Gemini): Required for personalized card generation
- MongoDB: Required for profile storage
- FastAPI: Required for API endpoints
- Pydantic: Required for data validation

### 14.2 New Dependencies
- None (uses existing infrastructure)

### 14.3 Integration Dependencies
- Profile endpoints must be available before frontend implementation
- Bingo generation integration must be completed before testing end-to-end flow

---

## 15. Risks & Mitigations

### 15.1 Technical Risks
- **Risk:** Profile data not correctly included in generation prompt
  - **Mitigation:** Comprehensive testing of prompt building, unit tests for prompt content
- **Risk:** Exploration rate calculation incorrect (wrong task distribution)
  - **Mitigation:** Clear calculation logic, test with various rates, verify in generated cards
- **Risk:** Prompt injection through profile description
  - **Mitigation:** Reuse existing sanitization logic, test with malicious inputs
- **Risk:** Profile updates not reflected in generation
  - **Mitigation:** Ensure profile is fetched fresh for each generation, test update → generate flow

### 15.2 User Experience Risks
- **Risk:** Users don't understand exploration rate concept
  - **Mitigation:** Clear explanation text, examples, tooltips
- **Risk:** Users set exploration rate incorrectly (e.g., want variety but set 0%)
  - **Mitigation:** Clear labels, helper text, examples of what each rate means
- **Risk:** Profile description too vague or too specific
  - **Mitigation:** Provide examples in placeholder text, character limit encourages conciseness
- **Risk:** Users expect existing cards to update when profile changes
  - **Mitigation:** Clear messaging that profile affects only new generations

### 15.3 Business Risks
- **Risk:** Low profile adoption
  - **Mitigation:** Make profile creation optional but visible, show benefits
- **Risk:** Profile data quality varies (some users write good descriptions, others don't)
  - **Mitigation:** Provide examples, character limit encourages focused descriptions

---

## 16. Acceptance Criteria

The feature is considered complete when:

1. ✅ Users can navigate to "/profile" page from homepage
2. ✅ Users can view their current sport profile and exploration rate on profile page
3. ✅ Users can enter/edit sport profile description (max 400 characters)
4. ✅ Character counter displays current count and enforces 400-character limit
5. ✅ Users can set exploration rate using slider or input (0-100%)
6. ✅ Users can save profile changes successfully
7. ✅ Profile data is stored in database correctly
8. ✅ Profile description is included in bingo generation prompts when provided
9. ✅ Exploration rate correctly influences task distribution in generated cards
10. ✅ When exploration_rate is 25% and card has 4 tasks, 3 tasks are related to profile and 1 is different
11. ✅ Profile updates affect only new bingo card generations (not existing cards)
12. ✅ Profile page shows success/error messages appropriately
13. ✅ Form validation prevents invalid inputs (description too long, rate out of range)
14. ✅ Unit tests pass for backend profile service and endpoints
15. ✅ Integration tests pass for profile → generation flow
16. ✅ Manual testing confirms UI/UX is intuitive and functional

---

## Appendix A: API Specification

### GET /api/users/{user_id}/profile

**Description:** Retrieve user's sport profile and exploration rate.

**Path Parameters:**
- `user_id` (string, required): User identifier

**Request Body:** None

**Response:**
- **200 OK:** Returns profile data
  ```json
  {
    "user_id": "gym_bro_001",
    "sport_profile": "I do jogging in the morning, usually 5-10km runs",
    "exploration_rate": 25.0
  }
  ```
- **404 Not Found:** User not found

---

### PUT /api/users/{user_id}/profile

**Description:** Update user's sport profile and/or exploration rate.

**Path Parameters:**
- `user_id` (string, required): User identifier

**Request Body:**
```json
{
  "sport_profile": "I do jogging in the morning, usually 5-10km runs",  // Optional, max 400 characters
  "exploration_rate": 25.0  // Optional, must be 0.0-100.0
}
```

**Response:**
- **200 OK:** Returns updated profile data
  ```json
  {
    "user_id": "gym_bro_001",
    "sport_profile": "I do jogging in the morning, usually 5-10km runs",
    "exploration_rate": 25.0
  }
  ```
- **400 Bad Request:** Invalid data
  - Description exceeds 400 characters
  - Exploration rate out of range (not 0-100)
- **404 Not Found:** User not found
- **500 Internal Server Error:** Update failed

**Notes:**
- Both fields are optional - partial updates allowed
- Setting `sport_profile` to `null` or empty string clears the profile
- `exploration_rate` defaults to 50.0 if not provided

---

## Appendix B: UI Mockup Description

### Profile Page Layout

```
┌─────────────────────────────────────────────────┐
│  Hidden Gym Bingo                    [Profile] │
│  Profile Settings                               │
├─────────────────────────────────────────────────┤
│                                                 │
│  Sport Profile                                  │
│  Describe your typical fitness activities:      │
│  ┌───────────────────────────────────────────┐ │
│  │ I do jogging in the morning, usually      │ │
│  │ 5-10km runs. I also do some strength     │ │
│  │ training at the gym twice a week.         │ │
│  │                                           │ │
│  └───────────────────────────────────────────┘ │
│  Characters: 145/400                            │
│                                                 │
│  Exploration Rate                               │
│  How different from your usual activities      │
│  should the bingo cards be?                    │
│                                                 │
│  ┌───────────────────────────────────────────┐ │
│  │ 0% ────────●─────────────── 100%         │ │
│  │           25%                              │ │
│  └───────────────────────────────────────────┘ │
│                                                 │
│  At 25%, 3 out of 4 tasks will be related to    │
│  your profile, and 1 will be different.        │
│                                                 │
│  [Save Profile]  [← Back to Home]              │
│                                                 │
└─────────────────────────────────────────────────┘
```

### Homepage with Profile Button

```
┌─────────────────────────────────────────────────┐
│  Hidden Gym Bingo                    [Profile] │
│  Welcome, Gym Bro!                              │
├─────────────────────────────────────────────────┤
│  Your Bingo Card                                │
│  [Bingo grid display]                           │
│                                                 │
│  [Regenerate Bingo] [Submit Activity →]        │
└─────────────────────────────────────────────────┘
```

### Character Limit Warning

When approaching or exceeding limit:
```
Characters: 405/400  (red text)
[Save Profile]  (disabled, grayed out)
```

### Success Message

After successful save:
```
✓ Profile saved successfully!  (green, auto-dismisses after 2-3 seconds)
```

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-01-23 | Development Team | Initial draft |
