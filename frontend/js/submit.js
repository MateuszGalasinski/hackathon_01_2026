// Hardcoded user for now
const HARDCODED_USER_ID = "gym_bro_001";
const MAX_WORDS = 300;
const API_ENDPOINT = `/api/users/${HARDCODED_USER_ID}/activities`;
const API_TIMEOUT = 10000; // 10 seconds

// Load user info when page loads
async function loadUserInfo() {
    try {
        const userResponse = await fetch(`/api/users/${HARDCODED_USER_ID}`);
        if (userResponse.ok) {
            const userData = await userResponse.json();
            document.getElementById('username').textContent = userData.username;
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

// Display feedback from successful submission
function displayFeedback(response) {
    // Clear any existing error messages first
    const errorArea = document.getElementById('errorArea');
    errorArea.style.display = 'none';
    errorArea.innerHTML = '';
    
    // Show feedback
    const feedbackArea = document.getElementById('feedbackArea');
    feedbackArea.style.display = 'block';
    
    let html = '<div class="feedback-success">';
    html += '<h3>✓ Activity Submitted!</h3>';
    
    if (response.completed_tasks && response.completed_tasks.length > 0) {
        html += `<p><strong>You completed ${response.completed_tasks.length} task(s) and earned ${response.points_earned} points!</strong></p>`;
        html += '<h4>Completed Tasks:</h4>';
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

// Submit activity to backend API
async function submitActivity(description) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), API_TIMEOUT);
    
    try {
        const response = await fetch(API_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ description }),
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
            
            throw new Error(errorMessage);
        }
        
        return await response.json();
    } catch (error) {
        clearTimeout(timeoutId);
        
        if (error.name === 'AbortError') {
            throw new Error('Submission is taking longer than expected. Please try again.');
        } else if (error.message) {
            throw error;
        } else {
            throw new Error('Unable to submit activity. Please check your internet connection and try again.');
        }
    }
}

// Handle form submission
async function handleFormSubmit(event) {
    event.preventDefault();
    
    // Clear previous feedback/errors when starting new submission
    const feedbackArea = document.getElementById('feedbackArea');
    const errorArea = document.getElementById('errorArea');
    feedbackArea.style.display = 'none';
    feedbackArea.innerHTML = '';
    errorArea.style.display = 'none';
    errorArea.innerHTML = '';
    
    // Validate form
    if (!validateForm()) {
        return;
    }
    
    const textarea = document.getElementById('activityDescription');
    const submitBtn = document.getElementById('submitActivityBtn');
    const description = textarea.value.trim();
    
    // Disable form during submission
    textarea.disabled = true;
    submitBtn.disabled = true;
    
    try {
        // Submit activity
        const response = await submitActivity(description);
        
        // Display feedback
        displayFeedback(response);
        
        // Clear form after successful submission
        clearForm();
    } catch (error) {
        // Display error (form data is preserved for retry)
        displayError(error.message);
    } finally {
        // Re-enable form
        textarea.disabled = false;
        submitBtn.disabled = false;
    }
}

// Initialize page when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Load user info
    loadUserInfo();
    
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
});
