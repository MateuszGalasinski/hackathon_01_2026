# Product Requirements Document: Multi-User Support

## Document Metadata
- **Title:** Multi-User Support with Simple Authentication
- **Author:** Development Team
- **Date:** 2026-01-24
- **Status:** Draft
- **Version:** 1.0
- **Stakeholders:** Development Team, Product Owner

---

## 1. Executive Summary

This feature enables the Mystery Bingo application to support multiple users, each with their own isolated data (bingo cards, activities, profile, points). Users identify themselves via a simple username/password login form on the homepage. New users are automatically created on first login. The system uses localStorage for session persistence on the frontend. This foundational feature prepares the application for future user-to-user interactions, such as sending extra bingo tasks to other users.

**Key Metrics:**
- User registration/login success rate > 99%
- Session persistence working across page refreshes
- Complete data isolation between users
- Zero hardcoded user references remaining in codebase

---

## 2. Problem Statement

### 2.1 Current State
- Application uses a hardcoded user (`gym_bro_001`) throughout frontend and backend
- All users share the same bingo card, activities, and profile
- No way to identify different users
- Cannot support user-to-user interactions
- No login/logout functionality

### 2.2 User Impact
- **Affected Users:** All users of the Hidden Gym Bingo application
- **Impact Severity:** High - Core multi-tenancy functionality missing
- **Frequency:** Every session - Users need to be identified on every visit

### 2.3 Business Impact
- Cannot support multiple users simultaneously
- Cannot implement future social features (user-to-user task challenges)
- No personalization or data isolation possible
- Cannot track individual user engagement

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
- Enable multiple users to use the application with isolated data
- Provide simple username/password login on the homepage
- Auto-create new users on first login attempt
- Persist user session across page refreshes using localStorage
- Protect all pages with login requirement (redirect to homepage if not logged in)
- Provide logout functionality
- Remove all hardcoded user references from codebase

### 3.2 Success Metrics
- **Primary Metrics:**
  - Login/registration success rate: 99.9%
  - Session persistence: Works across page refreshes and browser tabs
  - Data isolation: 100% separation between users
- **Secondary Metrics:**
  - Number of unique users registered
  - Average sessions per user
- **Success Definition:** Feature is successful when multiple users can independently use the application with completely isolated data, and the foundation is ready for user-to-user features.

### 3.3 Non-Goals
- Secure authentication (password hashing, JWT tokens, etc.)
- Password reset functionality
- Email verification
- Password complexity requirements
- Password validation on login (password is stored but not checked)
- OAuth/social login
- Admin user management
- User deletion functionality
- Rate limiting on login attempts

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **New User:** First-time visitor who wants to start using the bingo application
- **Returning User:** User who has previously logged in and wants to continue their progress

### 4.2 User Stories
- As a new user, I want to enter a username and password so that I can start using the application
- As a new user, I want my account to be created automatically so that I don't need a separate registration step
- As a returning user, I want to log in with my username so that I can access my bingo card and progress
- As a user, I want my session to persist across page refreshes so that I don't need to log in repeatedly
- As a user, I want to log out so that I can switch to a different account
- As a user, I want my data (bingo card, activities, profile) to be separate from other users

### 4.3 Key Use Cases

1. **Use Case 1: New User First Login (Auto-Registration)**
   - Scenario: User visits the application for the first time
   - Steps:
     1. User navigates to the homepage
     2. User sees login form (username and password fields)
     3. User enters desired username and password
     4. User clicks "Login" button
     5. System checks if username exists
     6. Username doesn't exist - system creates new user with provided username and password
     7. System stores user_id in localStorage
     8. System displays the user's new bingo card
   - Expected Outcome: New user account created, user logged in, empty bingo card displayed

2. **Use Case 2: Returning User Login**
   - Scenario: User who has previously used the application returns
   - Steps:
     1. User navigates to the homepage
     2. User enters their username and password
     3. User clicks "Login" button
     4. System finds existing user by username
     5. System stores user_id in localStorage
     6. System displays the user's existing bingo card with progress
   - Expected Outcome: User logged in, existing bingo card with progress displayed

3. **Use Case 3: Session Persistence**
   - Scenario: User refreshes the page or opens a new tab
   - Steps:
     1. User is logged in and viewing their bingo card
     2. User refreshes the page
     3. System checks localStorage for stored user_id
     4. System finds valid user_id
     5. System loads user's bingo card without requiring login
   - Expected Outcome: User remains logged in, sees their bingo card

4. **Use Case 4: Accessing Protected Page Without Login**
   - Scenario: User tries to access a page directly without being logged in
   - Steps:
     1. User navigates directly to /submit, /profile, or /summary
     2. System checks localStorage for stored user_id
     3. No user_id found
     4. System redirects user to homepage (login page)
   - Expected Outcome: User redirected to login page

5. **Use Case 5: Logout**
   - Scenario: User wants to log out or switch accounts
   - Steps:
     1. User clicks "Logout" button in header
     2. System clears user_id from localStorage
     3. System redirects to homepage (login page)
   - Expected Outcome: User logged out, login form displayed

6. **Use Case 6: Data Isolation**
   - Scenario: Two different users use the application
   - Steps:
     1. User A logs in, submits activities, completes tasks
     2. User A logs out
     3. User B logs in
     4. User B sees their own bingo card (not User A's)
   - Expected Outcome: Each user sees only their own data

---

## 5. Requirements

### 5.1 Functional Requirements

**FR-1: Login Form on Homepage**
- Display username and password input fields on the homepage when user is not logged in
- Display "Login" button to submit credentials
- Username field: required, text input
- Password field: required, password input (masked)

**FR-2: Auto-Registration**
- When username doesn't exist, create new user with provided username and password
- Generate unique user_id for new users
- Initialize user with default values (empty profile, 0 points, default exploration rate)

**FR-3: Login Processing**
- When username exists, log user in (no password validation required)
- Store user_id in localStorage upon successful login
- Redirect to bingo card view after login

**FR-4: Session Management**
- Check localStorage for user_id on page load
- If user_id exists and is valid, user is considered logged in
- If user_id doesn't exist or is invalid, show login form

**FR-5: Page Protection**
- All pages (/submit, /profile, /summary) must check for valid session
- Redirect to homepage if no valid session found
- Homepage shows login form if not logged in, bingo card if logged in

**FR-6: Logout Functionality**
- Provide logout button in header (visible when logged in)
- Clear user_id from localStorage on logout
- Redirect to homepage after logout

**FR-7: Remove Hardcoded User**
- Remove HARDCODED_USER_ID from all frontend JavaScript files
- Remove HARDCODED_USER_ID from all backend API endpoints
- All API calls must use the logged-in user's user_id

**FR-8: Data Isolation**
- All database queries must filter by user_id
- Bingo cards are user-specific
- Activity history is user-specific
- User profile is user-specific
- Points and clue claims are user-specific

### 5.2 Non-Functional Requirements

**Performance:**
- Login/registration response time < 500ms
- Session check on page load < 100ms

**Security:**
- Password stored in database (plain text acceptable for this version)
- No password validation on login (username-only identification)

**Compatibility:**
- Works in all modern browsers (Chrome, Firefox, Safari, Edge)
- LocalStorage must be available

**Reliability:**
- Session persists across page refreshes
- Session persists across browser tabs (same origin)

### 5.3 Technical Constraints
- Must use existing MongoDB database
- Must work with existing FastAPI backend
- Must use localStorage for session management (no server-side sessions)
- Cannot break existing functionality during migration

---

## 6. Proposed Solution

### 6.1 Solution Overview

Transform the homepage to show a login form when the user is not logged in. Upon login, store the user_id in localStorage. All pages check localStorage for user_id and redirect to login if not found. Remove all hardcoded user references and pass user_id dynamically to all API calls.

### 6.2 Key Features

- **Login Form:** Username/password form displayed on homepage when not logged in
- **Auto-Registration:** Seamless account creation on first login
- **Session Persistence:** localStorage-based session management
- **Page Protection:** Redirect to login for unauthenticated access
- **Logout:** Clear session and return to login form
- **Data Isolation:** User-specific data throughout the application

### 6.3 User Experience Flow

```
User visits homepage
    │
    ├─ Has user_id in localStorage?
    │       │
    │       ├─ YES → Validate user exists in DB
    │       │           │
    │       │           ├─ Valid → Show bingo card
    │       │           └─ Invalid → Clear localStorage, show login form
    │       │
    │       └─ NO → Show login form
    │
User submits login form
    │
    ├─ Username exists?
    │       │
    │       ├─ YES → Store user_id in localStorage, show bingo card
    │       └─ NO → Create user, store user_id in localStorage, show bingo card
    │
User clicks logout
    │
    └─ Clear localStorage, show login form
```

### 6.4 Technical Approach

**Frontend Changes:**
1. Modify `index.html` to include login form (hidden by default)
2. Modify `bingo.js` to:
   - Check localStorage for user_id on load
   - Show login form or bingo card based on session state
   - Handle login form submission
   - Add logout button functionality
3. Create shared auth utility (or inline in each page):
   - `getUserId()`: Get user_id from localStorage
   - `isLoggedIn()`: Check if user is logged in
   - `redirectIfNotLoggedIn()`: Redirect to homepage if not logged in
4. Modify `submit.js`, `profile.js`, `summary.js` to:
   - Check session on load, redirect if not logged in
   - Use dynamic user_id instead of hardcoded value

**Backend Changes:**
1. Add login/register endpoint: `POST /api/auth/login`
   - Request: `{ "username": string, "password": string }`
   - Response: `{ "user_id": string, "username": string, "is_new_user": boolean }`
2. Add user validation endpoint: `GET /api/auth/validate/{user_id}`
   - Response: `{ "valid": boolean, "username": string }`
3. Remove `HARDCODED_USER_ID` and `HARDCODED_USERNAME` from all endpoint files
4. Ensure all existing endpoints already accept user_id as path parameter (they do)

---

## 7. Design & User Interface

### 7.1 Design Principles
- Minimal friction for new users (auto-registration)
- Consistent with existing UI styling
- Clear visual distinction between logged-in and logged-out states

### 7.2 UI/UX Requirements

**Login Form (Homepage - Not Logged In):**
```
┌─────────────────────────────────────┐
│           Mystery Bingo             │
│                                     │
│    ┌─────────────────────────┐      │
│    │ Username               │      │
│    └─────────────────────────┘      │
│    ┌─────────────────────────┐      │
│    │ Password               │      │
│    └─────────────────────────┘      │
│    ┌─────────────────────────┐      │
│    │        Login           │      │
│    └─────────────────────────┘      │
│                                     │
│   New users are created             │
│   automatically on first login      │
│                                     │
└─────────────────────────────────────┘
```

**Header (Logged In):**
```
┌─────────────────────────────────────┐
│ Mystery Bingo                       │
│ Welcome, [Username]!     [Logout]   │
└─────────────────────────────────────┘
```

### 7.3 Visual States

**Login Form:**
- Normal state: Input fields with placeholder text
- Error state: Red border on inputs, error message below form
- Loading state: Login button shows "Logging in..." and is disabled

**Logout Button:**
- Styled consistently with other nav buttons
- Positioned in header near username

---

## 8. Data & API Requirements

### 8.1 Data Model

**Users Collection (Updated):**
```json
{
  "_id": ObjectId,
  "user_id": "string (UUID)",
  "username": "string (unique)",
  "password": "string (plain text)",
  "fitness_preferences": {},
  "sport_profile": "string or null",
  "exploration_rate": 50.0,
  "total_points": 0,
  "created_at": ISODate,
  "updated_at": ISODate or null,
  "daily_free_clue_claims": {}
}
```

**Indexes:**
- `username`: unique index (for login lookup)
- `user_id`: unique index (existing)

### 8.2 API Requirements

**New Endpoints:**

1. `POST /api/auth/login`
   - Request Body:
     ```json
     {
       "username": "string",
       "password": "string"
     }
     ```
   - Response (Success - 200):
     ```json
     {
       "user_id": "string",
       "username": "string",
       "is_new_user": boolean
     }
     ```
   - Behavior:
     - If username exists: Return existing user (ignore password)
     - If username doesn't exist: Create new user, return new user

2. `GET /api/auth/validate/{user_id}`
   - Response (Valid - 200):
     ```json
     {
       "valid": true,
       "username": "string"
     }
     ```
   - Response (Invalid - 404):
     ```json
     {
       "valid": false
     }
     ```

**Existing Endpoints (No Changes Needed):**
- All existing endpoints already use `user_id` as path parameter
- Remove hardcoded user checks that reject non-hardcoded users

### 8.3 Data Migration

**Existing Data:**
- Keep existing `gym_bro_001` user and their data
- Set username to "gymbro" for existing user
- No migration script required - one-time manual update or seed script

**New Index:**
- Add unique index on `username` field in users collection

---

## 9. Edge Cases & Error Handling

### 9.1 Edge Cases

| Edge Case | Handling |
|-----------|----------|
| Empty username | Show validation error, prevent submission |
| Empty password | Show validation error, prevent submission |
| Username with special characters | Allow (no restrictions) |
| Very long username | Allow (MongoDB handles) |
| localStorage disabled | Show error message asking user to enable localStorage |
| User deleted from DB but still in localStorage | Clear localStorage, show login form |
| Multiple tabs with different users | Last login wins (localStorage is shared) |
| Concurrent login attempts | Both succeed, last one's state persists |

### 9.2 Error Scenarios

| Error | User Message | Recovery |
|-------|--------------|----------|
| Network error during login | "Unable to connect. Please try again." | User can retry |
| Server error during login | "Something went wrong. Please try again." | User can retry |
| Invalid user_id in localStorage | (Silent) Clear localStorage, show login | Automatic |
| localStorage unavailable | "Please enable localStorage in your browser." | User must enable |

### 9.3 Validation Rules

**Username:**
- Required (cannot be empty)
- No length restrictions (reasonable limits handled by DB)
- No character restrictions

**Password:**
- Required (cannot be empty)
- No complexity requirements
- No length restrictions
- Stored as-is (plain text)

---

## 10. Dependencies & Risks

### 10.1 Dependencies

**Internal:**
- Existing User model in `domain/models.py`
- Existing user profile service
- All existing API endpoints

**External:**
- Browser localStorage API

**Technical:**
- MongoDB for user storage

### 10.2 Risks & Mitigation

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| localStorage cleared unexpectedly | Medium | Low | User simply logs in again |
| Username collisions | Low | Low | First user with username owns it |
| Breaking existing hardcoded user data | Medium | Medium | Keep gym_bro_001 user, test migration |
| Password stored in plain text | Low (intentional) | N/A | Documented as non-goal; future security PRD if needed |

---

## 11. Implementation Plan

### 11.1 Phases/Milestones

**Phase 1: Backend Auth Endpoints**
- Create `POST /api/auth/login` endpoint
- Create `GET /api/auth/validate/{user_id}` endpoint
- Add password field to User model
- Add unique index on username
- Remove hardcoded user checks from existing endpoints

**Phase 2: Frontend Login Flow**
- Add login form to homepage
- Implement localStorage session management
- Add session check and redirect logic to all pages
- Add logout button to header

**Phase 3: Remove Hardcoded References**
- Remove `HARDCODED_USER_ID` from all JS files
- Update all API calls to use dynamic user_id
- Test all user flows with multiple users

**Phase 4: Testing & Cleanup**
- Test with multiple simultaneous users
- Verify data isolation
- Test edge cases (logout, session expiry, etc.)

---

## 12. Testing Strategy

### 12.1 Testing Approach

**Unit Testing:**
- Login endpoint creates new user when username doesn't exist
- Login endpoint returns existing user when username exists
- Validate endpoint returns true for valid user_id
- Validate endpoint returns false for invalid user_id

**Integration Testing:**
- Full login flow (new user)
- Full login flow (existing user)
- Session persistence across page refresh
- Redirect to login when not authenticated
- Logout clears session

**End-to-End Testing:**
- User A logs in, creates data
- User A logs out
- User B logs in, sees empty data
- User A logs in again, sees their data

### 12.2 Test Scenarios

1. New user login → creates account, sees empty bingo card
2. Returning user login → sees existing bingo card with progress
3. Page refresh → remains logged in
4. Direct URL access without login → redirects to login
5. Logout → clears session, shows login form
6. Login after logout → works correctly
7. Two users → completely isolated data

---

## 13. Launch & Rollout Plan

### 13.1 Launch Strategy
- Full launch (no gradual rollout needed for this feature)
- Existing `gym_bro_001` user will have username "gymbro" for login

### 13.2 Rollback Plan
- Revert frontend changes to use hardcoded user
- Keep new backend endpoints (they don't break anything)
- LocalStorage data can be ignored

---

## 14. Future Considerations

### 14.1 User-to-User Interactions
This multi-user foundation enables future features:
- User can send an extra bingo task to another user
- User can view other users' completed tasks (if shared)
- Leaderboards comparing users
- Friend/challenge system

### 14.2 Security Enhancements (If Needed Later)
- Password hashing
- JWT token-based authentication
- Password reset functionality
- Rate limiting on login attempts
- Session expiration

---

## 15. Open Questions

1. ~~**Existing user migration:** Should the existing `gym_bro_001` user be given a specific username for login?~~ **Resolved:** Username will be "gymbro"
2. **Username display:** Should username be displayed exactly as entered, or formatted (e.g., capitalized)?
3. **Multiple browser/device sessions:** Should we handle this differently than "last login wins"?

---

## 16. Appendix

### 16.1 Files to Modify

**Backend:**
- `backend/app/domain/models.py` - Add password field to User model
- `backend/app/api/endpoints/` - Create new `auth.py` file
- `backend/app/api/endpoints/bingo.py` - Remove hardcoded user checks
- `backend/app/api/endpoints/activities.py` - Remove hardcoded user checks
- `backend/app/api/endpoints/profile.py` - Remove hardcoded user checks
- `backend/app/api/endpoints/clues.py` - Remove hardcoded user checks
- `backend/app/api/endpoints/summary.py` - Remove hardcoded user checks
- `backend/app/main.py` - Register auth router

**Frontend:**
- `frontend/index.html` - Add login form HTML
- `frontend/js/bingo.js` - Add login logic, remove hardcoded user
- `frontend/js/submit.js` - Add session check, use dynamic user_id
- `frontend/js/profile.js` - Add session check, use dynamic user_id
- `frontend/js/summary.js` - Add session check, use dynamic user_id
- `frontend/css/style.css` - Add login form styling

### 16.2 Change Log

| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2026-01-24 | 1.0 | Development Team | Initial draft |
