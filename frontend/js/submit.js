// Auth Utilities
const AUTH_STORAGE_KEY = 'mystery_bingo_user_id';

// Get user_id from localStorage
function getUserId() {
    return localStorage.getItem(AUTH_STORAGE_KEY);
}

// Check if user is logged in, redirect to login if not
function checkAuth() {
    const userId = getUserId();
    if (!userId) {
        window.location.href = '/';
        return false;
    }
    return true;
}

// Handle logout
function handleLogout() {
    localStorage.removeItem(AUTH_STORAGE_KEY);
    window.location.href = '/';
}

// Get API endpoint with dynamic user_id
function getApiEndpoint() {
    return `/api/users/${getUserId()}/activities`;
}

const MAX_WORDS = 300;
const API_TIMEOUT = 200_000_0; // 
const QA_TIMEOUT = 300_000_0; // 5 minutes for Q&A inactivity

// Q&A State Management
let qaState = {
    isActive: false,
    conversationHistory: [],
    currentQuestion: null,
    allQuestions: [],
    answeredQuestions: [],
    activityDescription: '',
    timeoutId: null
};

// Load user info when page loads
async function loadUserInfo() {
    const userId = getUserId();
    if (!userId) return;
    
    try {
        const userResponse = await fetch(`/api/users/${userId}`);
        if (userResponse.ok) {
            const userData = await userResponse.json();
            document.getElementById('username').textContent = userData.username;
        } else if (userResponse.status === 404) {
            // User not found - redirect to login
            localStorage.removeItem(AUTH_STORAGE_KEY);
            window.location.href = '/';
        }
    } catch (error) {
        console.error('Error loading user info:', error);
    }
}

// HTML escaping function to prevent XSS
function escapeHtml(text) {
    if (text == null) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Calculate word count from text
function calculateWordCount(text) {
    if (!text || !text.trim()) {
        return 0;
    }
    return text.trim().split(/\s+/).length;
}

// Update word counter display
function updateWordCounter() {
    const textarea = document.getElementById('activityDescription');
    const wordCountSpan = document.getElementById('wordCount');
    const wordCounter = wordCountSpan.parentElement;
    
    const wordCount = calculateWordCount(textarea.value);
    wordCountSpan.textContent = wordCount;
    
    // Update styling based on word count
    wordCounter.classList.remove('warning', 'error');
    if (wordCount > MAX_WORDS) {
        wordCounter.classList.add('error');
    } else if (wordCount > 250) {
        wordCounter.classList.add('warning');
    }
}

// Validate form before submission
function validateForm() {
    const textarea = document.getElementById('activityDescription');
    const description = textarea.value.trim();
    
    if (!description) {
        displayError('Please enter an activity description.');
        textarea.focus();
        return false;
    }
    
    const wordCount = calculateWordCount(description);
    if (wordCount > MAX_WORDS) {
        displayError(`Activity description must be 300 words or less. You have ${wordCount} words. Please shorten your description.`);
        textarea.focus();
        return false;
    }
    
    return true;
}

// Clear form and feedback areas
function clearForm() {
    const textarea = document.getElementById('activityDescription');
    const feedbackArea = document.getElementById('feedbackArea');
    const errorArea = document.getElementById('errorArea');
    
    textarea.value = '';
    feedbackArea.style.display = 'none';
    feedbackArea.innerHTML = '';
    errorArea.style.display = 'none';
    errorArea.innerHTML = '';
    updateWordCounter();
}

// Display error message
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

// Display feedback from successful submission - Enhanced to show all response fields
function displayFeedback(response) {
    try {
        console.log('displayFeedback called with response:', response);
        console.log('Response type:', typeof response);
        console.log('Response keys:', response ? Object.keys(response) : 'null/undefined');
        
        // Clear any existing error messages first
        const errorArea = document.getElementById('errorArea');
        if (errorArea) {
            errorArea.style.display = 'none';
            errorArea.innerHTML = '';
        }
        
        // Show feedback
        const feedbackArea = document.getElementById('feedbackArea');
        if (!feedbackArea) {
            console.error('feedbackArea element not found!');
            alert('ERROR: Feedback area element not found in DOM!');
            displayError('Feedback area not found. Please refresh the page.');
            return;
        }
        
        console.log('FeedbackArea found:', feedbackArea);
        console.log('Setting feedbackArea to visible');
        
        // Force visibility with multiple methods
        feedbackArea.style.display = 'block';
        feedbackArea.style.visibility = 'visible';
        feedbackArea.removeAttribute('hidden');
        feedbackArea.setAttribute('aria-hidden', 'false');
        
        let html = '<div class="feedback-success">';
        html += '<h3>✓ Activity Submitted!</h3>';
        
        // Activity Summary Section
        html += '<div class="activity-summary">';
        if (response.activity_id) {
            html += `<p><strong>Activity ID:</strong> ${escapeHtml(response.activity_id)}</p>`;
        }
        if (response.activity_date) {
            try {
                const date = new Date(response.activity_date);
                html += `<p><strong>Activity Date:</strong> ${date.toLocaleDateString()}</p>`;
            } catch (e) {
                html += `<p><strong>Activity Date:</strong> ${escapeHtml(String(response.activity_date))}</p>`;
            }
        }
        if (response.submitted_at) {
            try {
                const submitted = new Date(response.submitted_at);
                html += `<p><strong>Submitted At:</strong> ${submitted.toLocaleString()}</p>`;
            } catch (e) {
                html += `<p><strong>Submitted At:</strong> ${escapeHtml(String(response.submitted_at))}</p>`;
            }
        }
        if (response.description) {
            html += `<p><strong>Description:</strong> ${escapeHtml(response.description)}</p>`;
        }
        html += '</div>';
        
        // Points Summary
        html += `<p><strong>Points Earned:</strong> ${response.points_earned || 0}</p>`;
        
        // Process verification results
        const verificationResults = response.verification_results || [];
        console.log('Processing verification results:', verificationResults.length, 'results');
        
        // Completed Tasks Section
        const completedTasks = verificationResults.filter(r => r && r.is_completed === true);
        if (completedTasks.length > 0) {
            html += `<h4>✓ Completed Tasks (${completedTasks.length})</h4>`;
            html += '<ul>';
            completedTasks.forEach(result => {
                // Display clue instead of task name (mystery element)
                const displayText = escapeHtml(result.clue || result.task || 'Unknown task');
                html += `<li>${displayText}</li>`;
            });
            html += '</ul>';
        }
        
        // Close Matches Section (tasks with precise_clue but not completed, and not unrelated)
        const closeMatches = verificationResults.filter(r => {
            return r && 
                   r.precise_clue && 
                   r.is_completed !== true &&
                   r.feedback && 
                   r.feedback.toLowerCase().trim() !== 'unrelated';
        });
        console.log('Close matches found:', closeMatches.length);
        if (closeMatches.length > 0) {
            html += '<div class="precise-clues"><h4>💡 Close Matches</h4><ul>';
            closeMatches.forEach(result => {
                // Display clue instead of task name (mystery element)
                const clueText = escapeHtml(result.clue || result.task || 'Unknown task');
                const preciseClue = escapeHtml(result.precise_clue || '');
                html += `<li><strong>${clueText}:</strong> ${preciseClue}</li>`;
            });
            html += '</ul></div>';
        }
        
        // Other Tasks Section (no match, no precise_clue)
        const otherTasks = verificationResults.filter(r => r && r.is_completed !== true && !r.precise_clue);
        if (otherTasks.length > 0) {
            html += '<div class="other-tasks"><h4>Other Tasks</h4><ul>';
            otherTasks.forEach(result => {
                // Display clue instead of task name (mystery element)
                const clueText = escapeHtml(result.clue || result.task || 'Unknown task');
                const feedback = escapeHtml(result.feedback || 'No feedback');
                html += `<li>${clueText} - ${feedback}</li>`;
            });
            html += '</ul></div>';
        }
        
        // If no verification results at all, show a message
        if (verificationResults.length === 0) {
            html += '<p><em>No verification results available.</em></p>';
        }
        
        // Always show at least a success message even if response is minimal
        if (html === '<div class="feedback-success"><h3>✓ Activity Submitted!</h3><div class="activity-summary"></div><p><strong>Points Earned:</strong> 0</p>') {
            html += '<p>Your activity has been submitted successfully!</p>';
            if (response.verification_results && response.verification_results.length > 0) {
                html += '<p><em>Processing verification results...</em></p>';
            }
        }
        
        // Q&A Sessions (if any)
        if (response.qa_sessions && response.qa_sessions.length > 0) {
            html += '<div class="qa-sessions"><h4>Q&A History</h4>';
            response.qa_sessions.forEach(session => {
                // Display clue instead of task name (mystery element)
                const displayText = escapeHtml(session.clue || session.task || 'Unknown task');
                html += `<div class="qa-session"><strong>Task: ${displayText}</strong><ul>`;
                session.messages.forEach(msg => {
                    const roleLabel = msg.role === 'ai' ? 'AI' : 'You';
                    html += `<li><strong>${roleLabel}:</strong> ${escapeHtml(msg.content || '')}</li>`;
                });
                html += '</ul></div>';
            });
            html += '</div>';
        }
        
        html += '</div>';
        
        console.log('Setting feedbackArea innerHTML, length:', html.length);
        console.log('FeedbackArea element:', feedbackArea);
        console.log('FeedbackArea current display:', feedbackArea.style.display);
        
        // Force display to block again (in case something changed it)
        feedbackArea.style.display = 'block';
        feedbackArea.style.visibility = 'visible';
        feedbackArea.innerHTML = html;
        
        // Double-check it's visible
        const computedStyle = window.getComputedStyle(feedbackArea);
        console.log('FeedbackArea computed display:', computedStyle.display);
        console.log('FeedbackArea computed visibility:', computedStyle.visibility);
        console.log('FeedbackArea computed height:', computedStyle.height);
        console.log('FeedbackArea computed opacity:', computedStyle.opacity);
        
        // Verify the HTML was actually set
        if (feedbackArea.innerHTML.length === 0) {
            console.error('ERROR: innerHTML is empty after setting!');
            alert('ERROR: Feedback HTML was not set!');
        } else {
            console.log('HTML successfully set, length:', feedbackArea.innerHTML.length);
        }
        
        // Force a reflow to ensure the browser processes the display change
        void feedbackArea.offsetHeight;
        
        // Scroll to feedback
        try {
            feedbackArea.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        } catch (e) {
            console.warn('Could not scroll to feedback area:', e);
        }
        
        // Final verification after a short delay
        setTimeout(() => {
            const finalStyle = window.getComputedStyle(feedbackArea);
            console.log('Final check - FeedbackArea display:', finalStyle.display);
            console.log('Final check - FeedbackArea innerHTML length:', feedbackArea.innerHTML.length);
            if (finalStyle.display === 'none') {
                console.error('ERROR: FeedbackArea is still hidden after all attempts!');
                alert('ERROR: Feedback area is still hidden. Check CSS or JavaScript conflicts.');
            }
        }, 100);
        
        console.log('Feedback display completed. HTML set, element should be visible.');
    } catch (error) {
        console.error('Error in displayFeedback:', error);
        displayError('Failed to display feedback: ' + error.message);
    }
}

// Submit activity to backend API (with optional Q&A responses)
async function submitActivity(description, qaResponses = null) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), API_TIMEOUT);
    
    try {
        const body = { description };
        if (qaResponses && qaResponses.length > 0) {
            // Send ALL Q&A responses (cumulative) - not just the latest one
            body.qa_responses = qaResponses.map(qa => ({
                square_id: qa.square_id,
                question: qa.question,
                answer: qa.answer
            }));
            console.debug(`Submitting with ${qaResponses.length} Q&A response(s) (cumulative)`);
        } else {
            console.debug('Submitting initial activity (no Q&A responses)');
        }
        
        const response = await fetch(getApiEndpoint(), {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(body),
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Submission failed' }));
            let errorMessage = errorData.detail || 'Submission failed';
            
            // Handle specific error codes
            if (response.status === 404) {
                if (errorMessage.includes('bingo card')) {
                    errorMessage = 'No bingo card found for current month. Please generate a bingo card first.';
                } else {
                    errorMessage = 'User not found.';
                }
            } else if (response.status === 400) {
                // Validation error from backend
                errorMessage = errorData.detail || 'Invalid activity description.';
            } else if (response.status === 500) {
                errorMessage = 'Activity submission failed. Please try again later.';
            }
            
            console.error(`Activity submission failed with status ${response.status}: ${errorMessage}`);
            throw new Error(errorMessage);
        }
        
        const responseText = await response.text();
        console.log('Raw response text:', responseText);
        
        let responseData;
        try {
            responseData = JSON.parse(responseText);
            console.log('Parsed response data:', responseData);
            console.log('Response data type:', typeof responseData);
            console.log('Response data keys:', Object.keys(responseData || {}));
        } catch (parseError) {
            console.error('Failed to parse JSON response:', parseError);
            console.error('Response text was:', responseText);
            throw new Error('Invalid JSON response from server');
        }
        
        // Log response state for debugging
        if (responseData.qa_active && responseData.qa_requests && responseData.qa_requests.length > 0) {
            console.debug(`Response: Q&A active with ${responseData.qa_requests.length} question(s) - commit deferred`);
        } else {
            console.debug('Response: Q&A complete or not needed - commit successful');
            console.debug('Response has verification_results:', !!responseData.verification_results);
            console.debug('Response verification_results:', responseData.verification_results);
        }
        
        return responseData;
    } catch (error) {
        clearTimeout(timeoutId);
        
        if (error.name === 'AbortError') {
            console.error('Activity submission timed out');
            throw new Error('Submission is taking longer than expected. Please try again.');
        } else if (error.message) {
            throw error;
        } else {
            console.error('Activity submission failed with unknown error:', error);
            throw new Error('Unable to submit activity. Please check your internet connection and try again.');
        }
    }
}

// Handle form submission
async function handleFormSubmit(event) {
    event.preventDefault();
    
    // If Q&A is active, don't allow form submission
    if (qaState.isActive) {
        console.warn('Form submission blocked: Q&A flow is still active');
        displayError('Please answer all Q&A questions before submitting.');
        return;
    }
    
    // Clear previous feedback/errors when starting new submission
    const feedbackArea = document.getElementById('feedbackArea');
    const errorArea = document.getElementById('errorArea');
    feedbackArea.style.display = 'none';
    feedbackArea.innerHTML = '';
    errorArea.style.display = 'none';
    errorArea.innerHTML = '';
    
    // Validate form
    if (!validateForm()) {
        console.warn('Form validation failed');
        return;
    }
    
    const textarea = document.getElementById('activityDescription');
    const submitBtn = document.getElementById('submitActivityBtn');
    const description = textarea.value.trim();
    
    console.log('Activity submission started (initial submission)');
    
    // Disable form during submission
    textarea.disabled = true;
    submitBtn.disabled = true;
    
    try {
        // Submit activity (initial submission - no Q&A responses yet)
        const response = await submitActivity(description);
        
        // Check if Q&A is needed
        if (response.qa_requests && response.qa_requests.length > 0 && response.qa_active) {
            // Start Q&A flow - commit will happen later after Q&A is complete
            console.log(`Q&A flow started: ${response.qa_requests.length} question(s) received. Commit deferred until Q&A complete.`);
            startQAFlow(description, response);
        } else {
            // No Q&A needed - commit happened immediately
            console.log('Activity submission completed immediately (no Q&A needed). Commit successful.');
            console.log('About to call displayFeedback with response:', response);
            console.log('Response has verification_results?', !!response.verification_results);
            console.log('Response verification_results length:', response.verification_results?.length || 0);
            
            // Ensure we have a valid response object
            if (!response || typeof response !== 'object') {
                console.error('Invalid response object:', response);
                displayError('Invalid response from server. Please try again.');
                return;
            }
            
            displayFeedback(response);
            
            // Clear form input only (keep feedback visible)
            const textarea = document.getElementById('activityDescription');
            if (textarea) {
                textarea.value = '';
                updateWordCounter();
            }
        }
    } catch (error) {
        // Display error (form data is preserved for retry)
        console.error('Activity submission failed:', error);
        displayError(error.message);
    } finally {
        // Re-enable form (but keep disabled if Q&A is active)
        if (!qaState.isActive) {
            textarea.disabled = false;
            submitBtn.disabled = false;
        }
    }
}

// Start Q&A flow
function startQAFlow(description, response) {
    console.log('Initializing Q&A flow state');
    
    // Validate Q&A state before starting
    if (!description || description.trim().length === 0) {
        console.error('Cannot start Q&A flow: activity description is missing');
        displayError('Activity description is required for Q&A flow.');
        return;
    }
    
    if (!response.qa_requests || response.qa_requests.length === 0) {
        console.error('Cannot start Q&A flow: no questions provided');
        displayError('No Q&A questions received from server.');
        return;
    }
    
    qaState.isActive = true;
    qaState.activityDescription = description; // Preserve original description for all Q&A submissions
    qaState.allQuestions = response.qa_requests || [];
    qaState.answeredQuestions = []; // Cumulative array - will contain all answers
    qaState.conversationHistory = [];
    
    console.log(`Q&A flow initialized: ${qaState.allQuestions.length} question(s), original description preserved`);
    
    // Display Q&A chat interface
    displayQAChat();
    
    // Show first question
    if (qaState.allQuestions.length > 0) {
        const firstQuestion = qaState.allQuestions[0];
        qaState.currentQuestion = firstQuestion;
        addMessageToChat('ai', firstQuestion.question, firstQuestion.task, firstQuestion.question_number, firstQuestion.max_questions);
        
        // Start timeout
        resetQATimeout();
    }
    
    // Disable form during Q&A
    const textarea = document.getElementById('activityDescription');
    const submitBtn = document.getElementById('submitActivityBtn');
    textarea.disabled = true;
    submitBtn.disabled = true;
}

// Display Q&A chat interface
function displayQAChat() {
    const form = document.getElementById('activitySubmissionForm');
    if (!form) return;
    
    // Check if Q&A chat already exists
    let qaContainer = document.getElementById('qaChatContainer');
    if (!qaContainer) {
        // Create Q&A chat container
        qaContainer = document.createElement('div');
        qaContainer.id = 'qaChatContainer';
        qaContainer.className = 'qa-chat-container';
        
        // Insert after form
        form.parentNode.insertBefore(qaContainer, form.nextSibling);
    }
    
    qaContainer.style.display = 'block';
    
    // Build chat HTML
    let html = '<div class="qa-chat">';
    html += '<div class="qa-chat-header">';
    html += '<h3>Clarification Required</h3>';
    html += '<p>Please answer all questions to complete your submission.</p>';
    html += '</div>';
    html += '<div class="qa-chat-messages" id="qaChatMessages"></div>';
    html += '<div class="qa-chat-input-container">';
    html += '<textarea id="qaAnswerInput" placeholder="Type your answer here..." rows="3"></textarea>';
    html += '<button id="qaSubmitAnswerBtn" type="button">Send Answer</button>';
    html += '</div>';
    html += '</div>';
    
    qaContainer.innerHTML = html;
    
    // Add event listeners
    const answerInput = document.getElementById('qaAnswerInput');
    const submitAnswerBtn = document.getElementById('qaSubmitAnswerBtn');
    
    if (answerInput) {
        answerInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleQAAnswer();
            }
        });
    }
    
    if (submitAnswerBtn) {
        submitAnswerBtn.addEventListener('click', handleQAAnswer);
    }
}

// Hide Q&A chat interface
function hideQAChat() {
    const qaContainer = document.getElementById('qaChatContainer');
    if (qaContainer) {
        qaContainer.style.display = 'none';
    }
}

// Add message to Q&A chat
function addMessageToChat(role, content, taskContext = null, questionNumber = null, maxQuestions = null) {
    const message = {
        role: role,
        content: content,
        taskContext: taskContext,
        questionNumber: questionNumber,
        maxQuestions: maxQuestions,
        timestamp: new Date()
    };
    
    qaState.conversationHistory.push(message);
    
    // Update chat UI
    const messagesContainer = document.getElementById('qaChatMessages');
    if (!messagesContainer) return;
    
    const messageElement = createChatMessageElement(message);
    messagesContainer.appendChild(messageElement);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Create chat message element
function createChatMessageElement(message) {
    const div = document.createElement('div');
    div.className = `qa-message qa-message-${message.role}`;
    
    let html = '';
    if (message.role === 'ai') {
        html += '<div class="qa-message-header">';
        if (message.taskContext) {
            html += `<strong>For '${escapeHtml(message.taskContext)}':</strong>`;
        }
        if (message.questionNumber && message.maxQuestions) {
            html += ` <span class="qa-question-number">(Question ${message.questionNumber} of ${message.maxQuestions})</span>`;
        }
        html += ' <span class="qa-required-badge">Required</span>';
        html += '</div>';
    }
    html += `<div class="qa-message-content">${escapeHtml(message.content)}</div>`;
    html += `<div class="qa-message-time">${message.timestamp.toLocaleTimeString()}</div>`;
    
    div.innerHTML = html;
    return div;
}

// Handle Q&A answer submission
async function handleQAAnswer() {
    const answerInput = document.getElementById('qaAnswerInput');
    const submitAnswerBtn = document.getElementById('qaSubmitAnswerBtn');
    
    if (!answerInput || !qaState.currentQuestion) {
        console.error('Cannot submit Q&A answer: missing input or current question');
        return;
    }
    
    // Validate Q&A state consistency
    if (!qaState.isActive) {
        console.error('Cannot submit Q&A answer: Q&A flow is not active');
        displayError('Q&A flow is not active. Please refresh the page and try again.');
        return;
    }
    
    if (!qaState.activityDescription || qaState.activityDescription.trim().length === 0) {
        console.error('Cannot submit Q&A answer: original activity description is missing');
        displayError('Original activity description is missing. Please refresh the page and try again.');
        return;
    }
    
    const answer = answerInput.value.trim();
    if (!answer) {
        displayError('Please provide an answer.');
        return;
    }
    
    // Validate answer length (max 500 words)
    const wordCount = calculateWordCount(answer);
    if (wordCount > 500) {
        displayError('Answer must be 500 words or less. Please shorten your answer.');
        return;
    }
    
    // Disable input during submission
    answerInput.disabled = true;
    submitAnswerBtn.disabled = true;
    
    // Clear timeout
    clearQATimeout();
    
    try {
        // Add user answer to chat
        addMessageToChat('user', answer);
        
        // Store answered question (cumulative - all answers are preserved)
        qaState.answeredQuestions.push({
            square_id: qaState.currentQuestion.square_id,
            question: qaState.currentQuestion.question,
            answer: answer
        });
        
        console.log(`Q&A answer submitted (${qaState.answeredQuestions.length} total answer(s)). Re-verifying with original description + all Q&A responses.`);
        
        // Clear input
        answerInput.value = '';
        
        // Submit answer to backend with:
        // - Original activity description (preserved from initial submission)
        // - ALL Q&A responses (cumulative array, not just latest)
        const response = await submitActivity(
            qaState.activityDescription,
            qaState.answeredQuestions
        );
        
        // Check if more questions needed
        if (response.qa_requests && response.qa_requests.length > 0 && response.qa_active) {
            // More questions - continue Q&A flow (NO COMMIT yet)
            console.log(`Q&A continues: ${response.qa_requests.length} more question(s). Commit still deferred.`);
            const nextQuestion = response.qa_requests[0];
            qaState.currentQuestion = nextQuestion;
            addMessageToChat('ai', nextQuestion.question, nextQuestion.task, nextQuestion.question_number, nextQuestion.max_questions);
            
            // Reset timeout
            resetQATimeout();
        } else {
            // Q&A complete - commit happened on backend, show final results
            console.log('Q&A flow completed. Commit successful on backend. Showing final results.');
            console.log('About to call displayFeedback with response:', response);
            console.log('Response has verification_results?', !!response.verification_results);
            console.log('Response verification_results length:', response.verification_results?.length || 0);
            
            qaState.isActive = false;
            hideQAChat();
            
            // Ensure we have a valid response object
            if (!response || typeof response !== 'object') {
                console.error('Invalid response object:', response);
                displayError('Invalid response from server. Please try again.');
                return;
            }
            
            displayFeedback(response);
            
            // Clear form input only (keep feedback visible)
            const textarea = document.getElementById('activityDescription');
            const submitBtn = document.getElementById('submitActivityBtn');
            if (textarea) {
                textarea.value = '';
                updateWordCounter();
            }
            
            // Re-enable form
            if (textarea) textarea.disabled = false;
            if (submitBtn) submitBtn.disabled = false;
        }
    } catch (error) {
        console.error('Q&A answer submission failed:', error);
        displayError(error.message);
    } finally {
        // Re-enable input
        if (answerInput) answerInput.disabled = false;
        if (submitAnswerBtn) submitAnswerBtn.disabled = false;
        
        // Reset timeout if Q&A still active
        if (qaState.isActive) {
            resetQATimeout();
        }
    }
}

// Reset Q&A timeout
function resetQATimeout() {
    clearQATimeout();
    qaState.timeoutId = setTimeout(() => {
        cancelSubmissionDueToInactivity();
    }, QA_TIMEOUT);
}

// Clear Q&A timeout
function clearQATimeout() {
    if (qaState.timeoutId) {
        clearTimeout(qaState.timeoutId);
        qaState.timeoutId = null;
    }
}

// Cancel submission due to inactivity
function cancelSubmissionDueToInactivity() {
    console.warn('Q&A flow cancelled due to inactivity. No commit occurred.');
    qaState.isActive = false;
    clearQATimeout();
    hideQAChat();
    displayError('Activity submission cancelled due to inactivity. Please answer all questions to complete submission.');
    
    // Clear form to allow user to start over
    clearForm();
    
    // Re-enable form
    const textarea = document.getElementById('activityDescription');
    const submitBtn = document.getElementById('submitActivityBtn');
    if (textarea) textarea.disabled = false;
    if (submitBtn) submitBtn.disabled = false;
}

// Test function to verify feedback area works (can be called from console)
window.testFeedbackDisplay = function() {
    console.log('Testing feedback display...');
    const testResponse = {
        activity_id: 'test-123',
        description: 'Test activity',
        points_earned: 10,
        verification_results: [
            {
                square_id: 1,
                task: 'Test Task 1',
                is_completed: true,
                feedback: 'Completed!',
                precise_clue: null
            },
            {
                square_id: 2,
                task: 'Test Task 2',
                is_completed: false,
                feedback: 'Close match',
                precise_clue: 'You need to do X to complete this'
            }
        ]
    };
    displayFeedback(testResponse);
    console.log('Test feedback should now be visible. Check the feedbackArea element.');
};

// Initialize page when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is logged in
    if (!checkAuth()) return;
    
    // Load user info
    loadUserInfo();
    
    // Attach logout button handler
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }
    
    // Initialize activity submission form
    const form = document.getElementById('activitySubmissionForm');
    const textarea = document.getElementById('activityDescription');
    
    if (form && textarea) {
        // Add event listeners
        form.addEventListener('submit', handleFormSubmit);
        textarea.addEventListener('input', updateWordCounter);
        
        // Initialize word counter
        updateWordCounter();
    }
    
    // Log that page is ready
    console.log('Page initialized. Feedback area element:', document.getElementById('feedbackArea'));
    console.log('To test feedback display, run: testFeedbackDisplay()');
});
