# Product Requirements Document: User Journey Summary

## Document Metadata
- **Title:** User Journey Summary Feature
- **Author:** Product Team
- **Date:** 2026-01-24
- **Status:** Draft
- **Version:** 1.0
- **Stakeholders:** Product, Engineering, Design

---

## 1. Executive Summary

The User Journey Summary feature provides users with an engaging, personalized summary of their fitness journey by analyzing their completed bingo cards and activity submissions. The summary is generated via LLM service, combining the user's sport profile description with all their successfully completed bingo cards to highlight new activities they've tried and their most frequently fulfilled exercise types. The summary uses catchy, meme-inspired names to categorize users into fun fitness archetypes (e.g., "The Cardio Crusher", "The Gains Goblin", "The Flexibility Fiend", "The Protein Powder Pro", "The Rest Day Rebel", "The No Days Off Nomad"), making the fitness journey more engaging and shareable.

**Key Metrics:**
- User engagement: % of users who view their summary at least once per month
- Regeneration rate: % of summaries that are regenerated due to new activities
- User satisfaction: Positive feedback on summary quality and categorization accuracy

---

## 2. Problem Statement

### 2.1 Current State
- Users can view their profile settings (sport profile, exploration rate)
- Users can see individual bingo cards and completed tasks
- Users can view their activity submission history
- **Missing:** A consolidated, engaging view of the user's overall fitness journey that:
  - Highlights their achievements and new experiences
  - Identifies patterns in their fitness activities
  - Provides a fun, shareable summary of their fitness persona

### 2.2 User Impact
- Users lack a holistic view of their fitness journey across multiple bingo cards
- No easy way to see what new activities they've tried
- No insight into their fitness patterns or "type"
- Limited motivation from seeing only individual task completions

### 2.3 Business Impact
- Reduced user engagement and retention
- Missed opportunity for viral sharing (meme-worthy fitness personas)
- Lower user satisfaction due to lack of progress visibility

---

## 3. Goals & Success Criteria

### 3.1 Primary Goals
1. Provide users with an engaging, personalized summary of their fitness journey
2. Highlight new activities and patterns in their fitness behavior
3. Create shareable, meme-inspired fitness persona categorizations
4. Automatically regenerate summaries when new activities are completed

### 3.2 Success Metrics
- **Primary Metrics:**
  - **Summary View Rate:** 60% of active users view their summary at least once per month
  - **Regeneration Rate:** 80% of summaries are regenerated within 24 hours of new activity submissions
  - **User Satisfaction:** 4.0+ average rating (out of 5.0) on summary quality
  
- **Secondary Metrics:**
  - Time spent viewing summary page
  - Summary sharing rate (if sharing feature is added)
  - Return visits to summary page

- **Success Definition:** 
  - Feature is used by majority of active users
  - Summaries are accurate and engaging
  - Regeneration works reliably without user intervention

### 3.3 Non-Goals
- Social sharing features (may be added in future)
- Comparison with other users
- Historical trend charts or graphs
- Export functionality (may be added in future)
- Summary editing by users (LLM-generated only)

---

## 4. User Stories & Use Cases

### 4.1 Primary User Personas
- **The Achiever:** Wants to see all their accomplishments in one place
- **The Explorer:** Interested in seeing what new activities they've tried
- **The Meme Enthusiast:** Enjoys fun categorizations and shareable content
- **The Pattern Seeker:** Wants to understand their fitness habits and preferences

### 4.2 User Stories
- As a user, I want to view a summary of my fitness journey so that I can see my overall progress
- As a user, I want my summary to highlight new activities I've tried so that I can celebrate my exploration
- As a user, I want to see what type of fitness enthusiast I am so that I can share it with friends
- As a user, I want my summary to automatically update when I complete new activities so that it's always current
- As a user, I want to see my most common exercise types so that I understand my fitness patterns

### 4.3 Key Use Cases

1. **Use Case 1: View Summary**
   - Scenario: User navigates to profile page and clicks "View Summary"
   - Steps:
     1. User opens profile page
     2. User clicks "View Summary" button/link
     3. System checks if summary exists and is up-to-date
     4. If outdated or missing, system generates/regenerates summary
     5. System displays summary with fitness persona, new activities, and common exercise types
   - Expected Outcome: User sees an engaging, personalized summary of their journey

2. **Use Case 2: Automatic Regeneration**
   - Scenario: User submits a new activity that completes bingo card tasks
   - Steps:
     1. User submits activity via activity submission flow
     2. Activity is verified and tasks are marked complete
     3. System checks if summary exists and when it was last generated
     4. System checks if any new activities were submitted since last generation
     5. If new activities exist, system marks summary as "needs regeneration"
     6. Next time user views summary, it's regenerated automatically
   - Expected Outcome: Summary is always current without manual user action

3. **Use Case 3: First-Time Summary Generation**
   - Scenario: User with completed bingo cards views summary for first time
   - Steps:
     1. User navigates to summary view
     2. System detects no summary exists
     3. System retrieves user's sport profile and all completed bingo cards
     4. System calls LLM service to generate summary
     5. System stores generated summary with timestamp
     6. System displays summary to user
   - Expected Outcome: User sees their first personalized summary

---

## 5. Requirements

### 5.1 Functional Requirements

**FR-1: Summary Display**
- Summary must be accessible from the profile page via a "View Summary" button/link
- Summary must display:
  - User's fitness persona (meme-inspired category name)
  - List of new activities tried (from completed bingo cards)
  - Most frequently fulfilled exercise types
  - Brief narrative description of their journey

**FR-2: Summary Generation**
- Summary must be generated using LLM service (Gemini API)
- Summary generation must combine:
  - User's sport profile description (from user profile)
  - All successfully completed bingo cards (all squares marked as completed)
  - Task descriptions from completed squares
- Summary must be stored in database with generation timestamp

**FR-3: Automatic Regeneration**
- System must track when summary was last generated
- System must detect new activity submissions after last generation
- Summary must be automatically regenerated when user views it if new activities exist
- Regeneration must be transparent to user (no manual action required)

**FR-4: Fitness Persona Categorization**
- LLM must categorize user into a catchy, meme-inspired fitness persona
- Persona names should be based on internet memes or trends
- Persona should reflect the user's activity patterns
- Examples include (but not limited to):
  - **Strength & Power:** "The Gains Goblin", "The Protein Powder Pro", "The Swole Soul", "The Bench Press Beast", "The Deadlift Demon", "The Squat Squad Leader", "The Powerlifter Pro", "The Muscle Maven", "The Iron Addict", "The Bulk King"
  - **Cardio & Endurance:** "The Cardio Crusher", "The Runner Rabbit", "The Marathon Maniac", "The Treadmill Terror", "The Cycling Cyclone", "The Endurance Enthusiast", "The Sweat Slinger", "The Distance Demon", "The Pace Pusher", "The Heart Rate Hero"
  - **Flexibility & Balance:** "The Flexibility Fiend", "The Yoga Yogi", "The Stretch Specialist", "The Balance Boss", "The Zen Master", "The Contortionist", "The Mobility Maestro", "The Flexibility Freak", "The Bendy Beast", "The Limber Legend"
  - **CrossFit & HIIT:** "The CrossFit Chad", "The WOD Warrior", "The Burpee Bandit", "The HIIT Hero", "The Box Beast", "The AMRAP Addict", "The Metcon Monster", "The Functional Fitness Fanatic", "The Intensity Icon", "The Sweat Session Savage"
  - **Variety & Exploration:** "The Fitness Explorer", "The Activity Adventurer", "The Variety Vibe", "The Jack of All Gains", "The Fitness Chameleon", "The Mix Master", "The Switch-Up Specialist", "The All-Rounder", "The Fitness Nomad", "The Try-It-All Titan"
  - **Specialized Sports:** "The Climbing Crusher", "The Swimming Shark", "The Cycling Cyclone", "The Rowing Ruler", "The Boxing Beast", "The Martial Arts Master", "The Dance Dynamo", "The Tennis Titan", "The Basketball Baller", "The Soccer Star"
  - **Mindful & Recovery:** "The Rest Day Rebel", "The Recovery Ruler", "The Meditation Master", "The Chill Champion", "The Balance Builder", "The Mindful Mover", "The Zen Warrior", "The Peaceful Powerhouse", "The Calm Crusher", "The Serenity Seeker"
  - **Dedication & Consistency:** "The No Days Off Nomad", "The Consistency King", "The Daily Dedicator", "The Habit Hero", "The Routine Ruler", "The Discipline Demon", "The Commitment Crusher", "The Persistence Pro", "The Steady Stalwart", "The Reliable Rep"
  - **Beginner & Growth:** "The Fitness Freshman", "The Newbie Navigator", "The Starter Strong", "The Growth Guru", "The Progress Pro", "The Journey Juggernaut", "The First Steps Fighter", "The Beginner Beast", "The Learning Legend", "The Improvement Icon"

**FR-5: New Activities Highlighting**
- Summary must identify and highlight activities that were new to the user
- "New" activities are those that appear on bingo cards but weren't in the user's original sport profile
- Summary should celebrate exploration and trying new things

**FR-6: Exercise Type Analysis**
- Summary must identify the most frequently fulfilled types of exercises
- Analysis should group similar activities (e.g., "running", "cardio", "strength training")
- Summary should highlight top 3-5 exercise types

**FR-7: Data Requirements**
- Summary generation requires:
  - User's sport profile (optional, may be null)
  - All completed bingo cards (cards where all squares are completed)
  - Task descriptions from completed squares
- If user has no completed bingo cards, summary should indicate this

### 5.2 Non-Functional Requirements

**Performance:**
- Summary generation via LLM should complete within 10 seconds
- Summary display should load within 2 seconds (if already generated)
- Summary regeneration should not block user from viewing previous summary (show loading state)

**Security:**
- Summary data must be user-specific (only accessible by the user)
- LLM API calls must use secure API keys
- User data sent to LLM must be sanitized

**Accessibility:**
- Summary content must be readable by screen readers
- Summary page must be keyboard navigable
- Color contrast must meet WCAG 2.1 AA standards

**Compatibility:**
- Summary must display correctly on desktop and mobile browsers
- Summary must work with existing profile page layout

**Reliability:**
- If LLM generation fails, system should:
  - Show user-friendly error message
  - Allow retry
  - Fall back to cached summary if available
- Summary generation should have retry logic (max 3 retries with exponential backoff)

### 5.3 Technical Constraints
- Must use existing Gemini LLM API integration pattern
- Must use existing MongoDB database structure
- Must follow existing FastAPI endpoint patterns
- Must integrate with existing profile page frontend
- Must respect existing user authentication/authorization (currently hardcoded user)

---

## 6. Proposed Solution

### 6.1 Solution Overview
The solution adds a "View Summary" feature to the profile page that displays an LLM-generated summary of the user's fitness journey. The summary is generated by combining the user's sport profile with all their completed bingo cards, analyzing patterns, and creating an engaging narrative with meme-inspired persona categorization.

### 6.2 Key Features

**Feature 1: Summary View Page**
- New page/section accessible from profile
- Displays generated summary with persona, new activities, and exercise types
- Shows generation timestamp
- Loading state during generation

**Feature 2: Summary Generation Service**
- New backend service for summary generation
- Calls LLM with user profile and completed bingo cards
- Stores generated summary in database
- Handles regeneration logic

**Feature 3: Automatic Regeneration Detection**
- Tracks summary generation timestamp
- Detects new activity submissions
- Triggers regeneration on next view if needed

**Feature 4: LLM Prompt Engineering**
- Carefully crafted prompt for consistent, engaging summaries
- Includes instructions for meme-inspired persona names
- Ensures highlighting of new activities and exercise patterns

### 6.3 User Experience Flow

1. **Access Summary:**
   - User navigates to profile page (`/profile.html`)
   - User sees "View Summary" button/link
   - User clicks to view summary

2. **Summary Generation/Display:**
   - If summary doesn't exist or is outdated:
     - System shows loading state
     - System generates summary via LLM
     - System stores summary
   - If summary exists and is current:
     - System displays summary immediately
   - Summary shows:
     - Fitness persona (large, prominent)
     - Narrative description
     - New activities section
     - Most common exercise types section
     - Generation timestamp

3. **Regeneration:**
   - User completes new bingo card tasks via activity submission
   - System marks summary as needing regeneration
   - Next time user views summary, it's automatically regenerated

### 6.4 Technical Approach

**Backend Architecture:**
- New service: `SummaryGenerationService` (similar to `BingoGenerationService`)
- New endpoint: `GET /api/users/{user_id}/summary`
- New database field: `users.summary` (or separate `summaries` collection)
- Summary data model:
  ```python
  class UserSummary(BaseModel):
      user_id: str
      summary_text: str
      fitness_persona: str
      new_activities: List[str]
      common_exercise_types: List[str]
      generated_at: datetime
      last_activity_timestamp: datetime  # Track when last activity was before generation
  ```

**LLM Integration:**
- Use existing Gemini API client pattern
- Structured prompt with:
  - User's sport profile
  - List of all completed tasks from all completed bingo cards
  - Instructions for persona categorization
  - Instructions for identifying new activities
  - Instructions for exercise type analysis
- Response format: JSON with structured fields

**Frontend Integration:**
- Add "View Summary" button to profile page
- New summary view page or modal
- Loading states and error handling
- Responsive design matching existing UI

---

## 7. Design & User Interface

### 7.1 Design Principles
- **Engaging:** Use fun, meme-inspired language to make fitness journey exciting
- **Clear:** Easy to scan and understand at a glance
- **Celebratory:** Highlight achievements and new experiences
- **Consistent:** Match existing profile page design language

### 7.2 UI/UX Requirements

**Profile Page Integration:**
- Add "View Summary" button below profile form or in a new section
- Button should be prominent but not overwhelming
- Consider adding a badge/indicator if summary needs regeneration

**Summary Display:**
- **Header:** Large display of fitness persona name (e.g., "🏋️ The Gains Goblin")
- **Narrative:** 2-3 paragraph engaging description of their journey
- **New Activities Section:**
  - Heading: "New Adventures 🎯"
  - List of new activities tried
  - Each activity with a checkmark or icon
- **Exercise Types Section:**
  - Heading: "Your Fitness Style 💪"
  - Top 3-5 exercise types with frequency indicators
  - Visual representation (bars or badges)
- **Metadata:**
  - Small text showing "Generated on [date]"
  - Option to regenerate manually (if needed)

**Loading State:**
- Show spinner or skeleton screen during generation
- Message: "Generating your fitness journey summary..."
- Estimated time: "This may take a few seconds"

**Error State:**
- Friendly error message if generation fails
- Retry button
- Fallback to previous summary if available

### 7.3 Mockups/Wireframes
[To be created by design team]

**Key Elements:**
- Profile page with "View Summary" button
- Summary page layout with persona, narrative, sections
- Loading and error states

---

## 8. Data & API Requirements

### 8.1 Data Model

**User Summary Document (MongoDB):**
```javascript
{
  _id: ObjectId,
  user_id: "gym_bro_001",
  summary_text: "You're The Gains Goblin! ...",
  fitness_persona: "The Gains Goblin",
  new_activities: ["Rock Climbing", "Yoga", "Swimming"],
  common_exercise_types: [
    { type: "Strength Training", frequency: 15 },
    { type: "Cardio", frequency: 12 },
    { type: "Flexibility", frequency: 8 }
  ],
  generated_at: ISODate("2026-01-24T10:30:00Z"),
  last_activity_timestamp: ISODate("2026-01-23T15:45:00Z"),  // Last activity before generation
  created_at: ISODate("2026-01-24T10:30:00Z"),
  updated_at: ISODate("2026-01-24T10:30:00Z")
}
```

**Alternative: Store in users collection:**
```javascript
{
  user_id: "gym_bro_001",
  // ... existing fields ...
  summary: {
    summary_text: "...",
    fitness_persona: "The Gains Goblin",
    new_activities: [...],
    common_exercise_types: [...],
    generated_at: ISODate("..."),
    last_activity_timestamp: ISODate("...")
  }
}
```

### 8.2 API Requirements

**Endpoint: `GET /api/users/{user_id}/summary`**
- **Purpose:** Get or generate user's fitness journey summary
- **Parameters:**
  - `user_id` (path): User identifier
  - `regenerate` (query, optional): Force regeneration even if current
- **Response:**
  ```json
  {
    "user_id": "gym_bro_001",
    "summary_text": "You're The Gains Goblin! ...",
    "fitness_persona": "The Gains Goblin",
    "new_activities": ["Rock Climbing", "Yoga"],
    "common_exercise_types": [
      {"type": "Strength Training", "frequency": 15},
      {"type": "Cardio", "frequency": 12}
    ],
    "generated_at": "2026-01-24T10:30:00Z",
    "needs_regeneration": false
  }
  ```
- **Status Codes:**
  - `200`: Summary retrieved/generated successfully
  - `404`: User not found
  - `500`: Generation failed

**Endpoint: `POST /api/users/{user_id}/summary/regenerate`** (Optional)
- **Purpose:** Manually trigger summary regeneration
- **Response:** Same as GET endpoint
- **Status Codes:**
  - `200`: Regeneration successful
  - `404`: User not found
  - `500`: Generation failed

### 8.3 Data Migration
- No migration needed for existing users
- Summaries will be generated on-demand when users first view them
- Existing users with completed bingo cards will get summaries generated on first access

---

## 9. Edge Cases & Error Handling

### 9.1 Edge Cases

**Edge Case 1: User with No Completed Bingo Cards**
- **Description:** User has no completed bingo cards
- **Handling:** 
  - Summary should indicate user is just starting their journey
  - Persona should be beginner-focused (e.g., "The Fitness Freshman", "The Newbie Navigator", "The Starter Strong", "The Journey Juggernaut")
  - Message: "Complete your first bingo card to unlock your fitness persona!"

**Edge Case 2: User with No Sport Profile**
- **Description:** User hasn't set a sport profile
- **Handling:**
  - Generate summary based only on completed bingo cards
  - LLM prompt should handle missing profile gracefully
  - All activities from cards are considered "new" if no profile exists

**Edge Case 3: User with Only One Completed Card**
- **Description:** User has completed only one bingo card
- **Handling:**
  - Summary should still be generated
  - Focus on that one card's activities
  - Persona based on limited data (acknowledge it's early)

**Edge Case 4: LLM Generation Timeout**
- **Description:** LLM API call times out
- **Handling:**
  - Retry up to 3 times with exponential backoff
  - If all retries fail, show error message
  - Allow user to retry manually

**Edge Case 5: LLM Returns Invalid Format**
- **Description:** LLM response doesn't match expected structure
- **Handling:**
  - Validate response structure
  - Retry generation if invalid
  - Log error for monitoring

**Edge Case 6: Concurrent Summary Views**
- **Description:** User views summary while regeneration is in progress
- **Handling:**
  - Show loading state
  - Wait for current generation to complete
  - Return newly generated summary

**Edge Case 7: No New Activities Since Last Generation**
- **Description:** User views summary but no new activities since last generation
- **Handling:**
  - Return cached summary immediately
  - No regeneration needed
  - Show "up to date" indicator

### 9.2 Error Scenarios

**Error Scenario 1: LLM API Failure**
- **User Message:** "We're having trouble generating your summary. Please try again in a moment."
- **Recovery:** Retry button, fallback to cached summary if available

**Error Scenario 2: Database Error**
- **User Message:** "Unable to save your summary. Please try again."
- **Recovery:** Retry button

**Error Scenario 3: User Not Found**
- **User Message:** "User profile not found."
- **Recovery:** Redirect to profile creation or home page

**Error Scenario 4: Missing Required Data**
- **User Message:** "Unable to generate summary. Please complete at least one bingo card."
- **Recovery:** Link to bingo card page

### 9.3 Validation Rules

**Input Validation:**
- `user_id` must be valid and exist in database
- `regenerate` query parameter must be boolean if provided

**Business Rule Validations:**
- Summary can only be generated if user has at least one completed bingo card (or handle gracefully if none)
- Regeneration only occurs if new activities exist (unless forced)
- Summary generation requires valid LLM API key

---

## 10. Dependencies & Risks

### 10.1 Dependencies

**Internal:**
- User profile service (for sport profile retrieval)
- Bingo card service (for retrieving completed cards)
- Activity history service (for detecting new activities)
- Database schema (users, bingo_cards collections)

**External:**
- Google Gemini API (for LLM generation)
- MongoDB (for data storage)

**Technical:**
- FastAPI framework (existing)
- Pydantic models (existing)
- Existing LLM client setup (from bingo generation service)

### 10.2 Risks & Mitigation

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| LLM API rate limits or downtime | High | Medium | Implement retry logic, caching, graceful degradation |
| LLM generation cost increases | Medium | Low | Monitor API usage, optimize prompts for token efficiency |
| Summary quality inconsistent | Medium | Medium | Refine prompts, add validation, user feedback loop |
| Performance issues with large activity history | Medium | Low | Limit data sent to LLM, paginate if needed |
| Persona names become outdated | Low | Low | Update prompt periodically, allow manual refresh |
| Database storage growth | Low | Low | Summaries are small, consider archival for old summaries |

---

## 11. Implementation Plan

### 11.1 Phases/Milestones

**Phase 1: Backend Service & API (Week 1-2)**
- Create `SummaryGenerationService`
- Implement LLM prompt engineering
- Create summary data model
- Implement database storage
- Create GET endpoint for summary retrieval/generation
- Add regeneration detection logic
- Unit tests for service

**Phase 2: Frontend Integration (Week 2-3)**
- Add "View Summary" button to profile page
- Create summary display page/component
- Implement loading and error states
- Integrate with backend API
- Responsive design
- Frontend tests

**Phase 3: Testing & Refinement (Week 3-4)**
- End-to-end testing
- LLM prompt refinement based on output quality
- Performance testing
- User acceptance testing
- Bug fixes and polish

**Phase 4: Launch (Week 4)**
- Deploy to production
- Monitor metrics
- Gather user feedback
- Iterate based on feedback

### 11.2 Timeline
- **Start Date:** 2026-01-24
- **Target Launch:** 2026-02-21 (4 weeks)
- **Key Milestones:**
  - Backend complete: 2026-02-07
  - Frontend complete: 2026-02-14
  - Testing complete: 2026-02-18
  - Production launch: 2026-02-21

### 11.3 Resource Requirements
- **Team:**
  - 1 Backend Engineer (full-time, 2 weeks)
  - 1 Frontend Engineer (full-time, 1 week)
  - 1 QA Engineer (part-time, 1 week)
  - Product Manager (oversight)
- **Budget:**
  - LLM API costs: ~$0.01-0.05 per summary generation (estimate)
  - Storage: Negligible (small documents)
- **Infrastructure:**
  - Existing infrastructure sufficient
  - May need to monitor LLM API rate limits

---

## 12. Testing Strategy

### 12.1 Testing Approach

**Unit Testing:**
- `SummaryGenerationService` methods
- LLM prompt building logic
- Regeneration detection logic
- Data model validation

**Integration Testing:**
- API endpoint with database
- LLM API integration
- End-to-end summary generation flow
- Regeneration trigger on activity submission

**End-to-End Testing:**
- User views summary from profile page
- Summary generation for new user
- Summary regeneration after new activity
- Error handling scenarios

**User Acceptance Testing:**
- Summary quality and accuracy
- Persona categorization appropriateness
- New activities identification correctness
- Exercise type analysis accuracy

### 12.2 Test Scenarios

1. **Generate summary for user with completed cards and profile**
2. **Generate summary for user with no profile**
3. **Generate summary for user with no completed cards**
4. **Regenerate summary after new activity submission**
5. **View summary when already generated and current**
6. **Handle LLM API failure gracefully**
7. **Handle database errors**
8. **Concurrent summary generation requests**

### 12.3 Performance Testing
- Summary generation time < 10 seconds (p95)
- Summary retrieval time < 2 seconds (p95)
- Handle 100 concurrent summary generation requests
- LLM API rate limit handling

---

## 13. Launch & Rollout Plan

### 13.1 Launch Strategy
- **Gradual Rollout:** Start with internal testing, then beta users, then full launch
- **Target User Segments:** All users (feature is opt-in via profile page)

### 13.2 Rollout Phases

**Phase 1: Internal Testing (Week 4)**
- Team members test feature
- Fix critical bugs
- Refine LLM prompts based on output

**Phase 2: Beta Testing (Week 4-5)**
- 10-20 active users
- Gather feedback on summary quality
- Monitor performance and errors

**Phase 3: Full Launch (Week 5)**
- Release to all users
- Monitor metrics
- Gather user feedback

### 13.3 Rollback Plan
- **Conditions for Rollback:**
  - Critical bugs affecting user data
  - LLM API costs exceeding budget significantly
  - Performance degradation
- **Rollback Procedure:**
  - Disable "View Summary" button via feature flag
  - Keep backend code for future re-enablement
  - Communicate to users if needed

---

## 14. Monitoring & Analytics

### 14.1 Key Metrics to Track

**Engagement Metrics:**
- Summary view count (daily/weekly/monthly)
- Unique users viewing summaries
- Summary regeneration rate
- Time spent viewing summary page

**Quality Metrics:**
- LLM generation success rate
- Average generation time
- User feedback/satisfaction scores
- Summary accuracy (manual spot checks)

**Technical Metrics:**
- LLM API error rate
- Database query performance
- API endpoint response times
- Error rates by error type

### 14.2 Monitoring & Alerts

**Alerts:**
- LLM API error rate > 5%
- Summary generation failure rate > 10%
- Average generation time > 15 seconds
- Database errors

**Dashboards:**
- Summary generation volume over time
- Success/failure rates
- User engagement trends
- LLM API usage and costs

### 14.3 Post-Launch Analysis
- Weekly review of metrics for first month
- User feedback collection and analysis
- LLM prompt refinement based on output quality
- A/B testing of different persona naming styles (if needed)

---

## 15. Open Questions & Decisions Needed

1. **Storage Location:** Should summaries be stored in `users` collection or separate `summaries` collection?
   - **Decision Needed From:** Engineering Lead
   - **Recommendation:** Separate collection for better scalability

2. **Summary Retention:** How long should summaries be retained? Should old summaries be archived?
   - **Decision Needed From:** Product Manager
   - **Recommendation:** Keep all summaries, archive after 1 year of inactivity

3. **Manual Regeneration:** Should users be able to manually trigger regeneration?
   - **Decision Needed From:** Product Manager
   - **Recommendation:** Yes, add "Regenerate" button for user control

4. **Persona Refresh:** How often should persona names/categories be updated to stay current with memes/trends?
   - **Decision Needed From:** Product Manager
   - **Recommendation:** Quarterly review and update

5. **Sharing Feature:** Should summaries be shareable (social media, etc.)?
   - **Decision Needed From:** Product Manager
   - **Status:** Out of scope for v1, consider for v2

---

## 16. Alternatives Considered

### 16.1 Alternative 1: Pre-computed Summaries
- **Description:** Generate summaries on a schedule (e.g., daily) for all users
- **Pros:** 
  - Faster user experience (no generation wait)
  - Predictable LLM API usage
- **Cons:**
  - Wasted computation for users who never view summaries
  - Storage costs for all users
  - Less real-time
- **Why Not Chosen:** On-demand generation is more efficient and ensures summaries are always current when viewed

### 16.2 Alternative 2: Rule-Based Summaries
- **Description:** Use predefined rules instead of LLM to generate summaries
- **Pros:**
  - No LLM API costs
  - Faster generation
  - More predictable output
- **Cons:**
  - Less engaging and personalized
  - Harder to create meme-inspired personas
  - Less natural language
- **Why Not Chosen:** LLM generation provides much more engaging, personalized, and creative summaries that align with the product's fun, meme-inspired approach

### 16.3 Alternative 3: Summary as Part of Profile
- **Description:** Show summary directly on profile page instead of separate view
- **Pros:**
  - Simpler navigation
  - One less page to maintain
- **Cons:**
  - Profile page becomes cluttered
  - Summary might be too long for profile page
  - Less focus on summary content
- **Why Not Chosen:** Separate view allows summary to be the focus and provides better user experience for the engaging content

---

## 17. Appendices

### 17.1 Glossary
- **Fitness Persona:** A catchy, meme-inspired category name that describes a user's fitness type. Examples include "The Gains Goblin", "The Cardio Crusher", "The Flexibility Fiend", "The CrossFit Chad", "The Protein Powder Pro", "The No Days Off Nomad", "The Rest Day Rebel", "The WOD Warrior", and many more (see FR-4 for comprehensive list).
- **Completed Bingo Card:** A bingo card where all squares have been marked as completed
- **New Activity:** An activity from a bingo card that wasn't mentioned in the user's original sport profile
- **Exercise Type:** A category of exercises (e.g., "Strength Training", "Cardio", "Flexibility")

### 17.2 References
- [LLM Bingo Generation PRD](./llm_bingo_generation_prd.md) - Reference for LLM integration patterns
- [Activity Submission PRD](./activity_submission_prd.md) - Reference for activity data structure
- [User Profile Service](../backend/app/services/user_profile.py) - Existing profile service implementation
- [Bingo Generation Service](../backend/app/services/bingo_generation.py) - Reference for LLM service pattern

### 17.3 Change Log

| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2026-01-24 | 1.0 | Product Team | Initial draft |

---

## Notes

- This PRD assumes the existing hardcoded user system. When multi-user support is added, summary access control should be reviewed.
- LLM prompt engineering will be critical for summary quality. Consider creating a separate document for prompt specifications.
- Persona names should be reviewed periodically to ensure they remain current and appropriate. The examples provided in FR-4 are illustrative - the LLM should generate creative, context-appropriate personas based on user activity patterns. The goal is variety and personalization, not limiting to a fixed list.
- Consider adding summary sharing features in a future version if user demand exists.
- The persona categorization should feel fun and engaging while remaining respectful and inclusive. Avoid personas that could be perceived as negative stereotypes or offensive.
