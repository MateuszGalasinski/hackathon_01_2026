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

// DOM elements
const sportProfileTextarea = document.getElementById('sportProfile');
const explorationRateSlider = document.getElementById('explorationRate');
const explorationRateValue = document.getElementById('explorationRateValue');
const explorationDescription = document.getElementById('explorationDescription');
const characterCount = document.getElementById('characterCount');
const saveButton = document.getElementById('saveButton');
const profileForm = document.getElementById('profileForm');
const messageDiv = document.getElementById('message');

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Check if user is logged in
    if (!checkAuth()) return;
    
    loadProfile();
    setupEventListeners();
    
    // Attach logout button handler
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }
    
    // Add event listener for View Summary button
    const viewSummaryBtn = document.getElementById('viewSummaryBtn');
    if (viewSummaryBtn) {
        viewSummaryBtn.addEventListener('click', () => {
            window.location.href = '/summary';
        });
    }
});

function setupEventListeners() {
    // Character counter
    sportProfileTextarea.addEventListener('input', updateCharacterCount);
    
    // Exploration rate slider
    explorationRateSlider.addEventListener('input', updateExplorationRate);
    
    // Form submission
    profileForm.addEventListener('submit', handleFormSubmit);
}

async function loadProfile() {
    const userId = getUserId();
    if (!userId) return;
    
    try {
        const response = await fetch(`/api/users/${userId}/profile`);
        if (!response.ok) {
            if (response.status === 404) {
                // User not found - redirect to login
                localStorage.removeItem(AUTH_STORAGE_KEY);
                window.location.href = '/';
                return;
            }
            throw new Error('Failed to load profile');
        }
        
        const profile = await response.json();
        
        // Populate form fields
        if (profile.sport_profile) {
            sportProfileTextarea.value = profile.sport_profile;
        }
        
        if (profile.exploration_rate !== undefined) {
            explorationRateSlider.value = profile.exploration_rate;
            updateExplorationRate();
        }
        
        // Update character count
        updateCharacterCount();
    } catch (error) {
        console.error('Error loading profile:', error);
        showMessage('Failed to load profile. Please refresh the page.', 'error');
    }
}

function updateCharacterCount() {
    const count = sportProfileTextarea.value.length;
    characterCount.textContent = count;
    
    // Update styling based on count
    if (count > 400) {
        characterCount.style.color = 'red';
        saveButton.disabled = true;
    } else {
        characterCount.style.color = '';
        saveButton.disabled = false;
    }
}

function updateExplorationRate() {
    const rate = parseInt(explorationRateSlider.value);
    explorationRateValue.textContent = `${rate}%`;
    
    // Calculate task distribution (assuming 2x2 card = 4 tasks)
    const totalTasks = 4;
    const relatedPercentage = 100 - rate;
    const relatedCount = Math.round((relatedPercentage / 100) * totalTasks);
    const explorationCount = totalTasks - relatedCount;
    
    // Update description
    explorationDescription.textContent = 
        `At ${rate}%, ${relatedCount} out of ${totalTasks} tasks will be related to your profile, and ${explorationCount} will be different.`;
}

async function handleFormSubmit(event) {
    event.preventDefault();
    
    // Validate form
    if (!validateProfileForm()) {
        return;
    }
    
    // Disable save button and show loading state
    saveButton.disabled = true;
    saveButton.textContent = 'Saving...';
    
    try {
        const sportProfile = sportProfileTextarea.value.trim() || null;
        const explorationRate = parseFloat(explorationRateSlider.value);
        
        const userId = getUserId();
        if (!userId) return;
        
        const response = await fetch(`/api/users/${userId}/profile`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                sport_profile: sportProfile,
                exploration_rate: explorationRate
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to save profile');
        }
        
        // Show success message
        showMessage('Profile saved successfully!', 'success');
        
        // Re-enable save button
        saveButton.disabled = false;
        saveButton.textContent = 'Save Profile';
        
    } catch (error) {
        console.error('Error saving profile:', error);
        showMessage(`Failed to save profile: ${error.message}`, 'error');
        
        // Re-enable save button
        saveButton.disabled = false;
        saveButton.textContent = 'Save Profile';
    }
}

function validateProfileForm() {
    const sportProfile = sportProfileTextarea.value.trim();
    
    // Check character limit
    if (sportProfile.length > 400) {
        showMessage('Sport profile description must be 400 characters or less.', 'error');
        return false;
    }
    
    // Check exploration rate range
    const explorationRate = parseFloat(explorationRateSlider.value);
    if (isNaN(explorationRate) || explorationRate < 0 || explorationRate > 100) {
        showMessage('Exploration rate must be between 0 and 100.', 'error');
        return false;
    }
    
    return true;
}

function showMessage(message, type) {
    messageDiv.textContent = message;
    messageDiv.className = `message ${type}`;
    messageDiv.style.display = 'block';
    
    // Auto-dismiss success messages after 3 seconds
    if (type === 'success') {
        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 3000);
    }
}
