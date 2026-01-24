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

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Check if user is logged in
    if (!checkAuth()) return;
    
    loadSummary();
    
    // Attach logout button handler
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }
    
    // Add event listeners
    const retryBtn = document.getElementById('retryBtn');
    const regenerateBtn = document.getElementById('regenerateBtn');
    
    if (retryBtn) {
        retryBtn.addEventListener('click', loadSummary);
    }
    
    if (regenerateBtn) {
        regenerateBtn.addEventListener('click', () => {
            loadSummary(true); // Force regeneration
        });
    }
});

async function loadSummary(forceRegenerate = false) {
    const userId = getUserId();
    if (!userId) return;
    
    // Show loading state
    showLoadingState();
    
    try {
        const url = `/api/users/${userId}/summary${forceRegenerate ? '?regenerate=true' : ''}`;
        const response = await fetch(url);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Failed to load summary' }));
            throw new Error(errorData.detail || 'Failed to load summary');
        }
        
        const summary = await response.json();
        displaySummary(summary);
        
    } catch (error) {
        console.error('Error loading summary:', error);
        showErrorState(error.message);
    }
}

function showLoadingState() {
    const loadingState = document.getElementById('loadingState');
    const errorState = document.getElementById('errorState');
    const summaryContent = document.getElementById('summaryContent');
    
    if (loadingState) loadingState.style.display = 'block';
    if (errorState) errorState.style.display = 'none';
    if (summaryContent) summaryContent.style.display = 'none';
}

function showErrorState(message) {
    const loadingState = document.getElementById('loadingState');
    const errorState = document.getElementById('errorState');
    const summaryContent = document.getElementById('summaryContent');
    const errorMessage = document.getElementById('errorMessage');
    
    if (loadingState) loadingState.style.display = 'none';
    if (errorState) errorState.style.display = 'block';
    if (summaryContent) summaryContent.style.display = 'none';
    if (errorMessage) errorMessage.textContent = message;
}

function displaySummary(summary) {
    const loadingState = document.getElementById('loadingState');
    const errorState = document.getElementById('errorState');
    const summaryContent = document.getElementById('summaryContent');
    
    if (loadingState) loadingState.style.display = 'none';
    if (errorState) errorState.style.display = 'none';
    if (summaryContent) summaryContent.style.display = 'block';
    
    // Display generated timestamp
    const generatedAt = document.getElementById('generatedAt');
    if (generatedAt && summary.generated_at) {
        const date = new Date(summary.generated_at);
        generatedAt.textContent = date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }
    
    // Display fully completed bingo cards count
    const fullyCompletedCardsCount = document.getElementById('fullyCompletedCardsCount');
    if (fullyCompletedCardsCount) {
        const count = summary.fully_completed_bingo_cards_count !== undefined 
            ? summary.fully_completed_bingo_cards_count 
            : (summary.completed_bingo_cards_count !== undefined ? summary.completed_bingo_cards_count : 0);
        fullyCompletedCardsCount.textContent = count;
    }
    
    // Display total completed tasks count
    const completedTasksCount = document.getElementById('completedTasksCount');
    if (completedTasksCount) {
        const count = summary.completed_tasks_count !== undefined 
            ? summary.completed_tasks_count 
            : 0;
        completedTasksCount.textContent = count;
    }
    
    // Display title
    const summaryTitle = document.getElementById('summaryTitle');
    if (summaryTitle) {
        summaryTitle.textContent = summary.title || summary.fitness_persona || 'Your Fitness Journey';
    }
    
    // Display welcome message
    const welcomeMessage = document.getElementById('welcomeMessage');
    if (welcomeMessage) {
        welcomeMessage.textContent = summary.welcome_message || '';
    }
    
    // Display journey details
    const journeyDetails = document.getElementById('journeyDetails');
    if (journeyDetails) {
        journeyDetails.textContent = summary.journey_details || summary.summary_text || '';
    }
    
    // Display new activities
    const newActivitiesList = document.getElementById('newActivitiesList');
    const newActivitiesSection = document.getElementById('newActivitiesSection');
    
    if (newActivitiesList && newActivitiesSection) {
        if (summary.new_activities && summary.new_activities.length > 0) {
            newActivitiesList.innerHTML = '';
            summary.new_activities.forEach(activity => {
                const li = document.createElement('li');
                li.textContent = `✓ ${activity}`;
                newActivitiesList.appendChild(li);
            });
            newActivitiesSection.style.display = 'block';
        } else {
            newActivitiesSection.style.display = 'none';
        }
    }
    
    // Display exercise types
    const exerciseTypesList = document.getElementById('exerciseTypesList');
    const exerciseTypesSection = document.getElementById('exerciseTypesSection');
    
    if (exerciseTypesList && exerciseTypesSection) {
        if (summary.common_exercise_types && summary.common_exercise_types.length > 0) {
            exerciseTypesList.innerHTML = '';
            summary.common_exercise_types.forEach(et => {
                const div = document.createElement('div');
                div.className = 'exercise-type-item';
                
                const typeName = document.createElement('span');
                typeName.className = 'exercise-type-name';
                typeName.textContent = et.type;
                
                const frequency = document.createElement('span');
                frequency.className = 'exercise-type-frequency';
                frequency.textContent = `${et.frequency} time${et.frequency !== 1 ? 's' : ''}`;
                
                // Create visual bar
                const barContainer = document.createElement('div');
                barContainer.className = 'exercise-type-bar-container';
                
                const maxFrequency = Math.max(...summary.common_exercise_types.map(e => e.frequency));
                const percentage = (et.frequency / maxFrequency) * 100;
                
                const bar = document.createElement('div');
                bar.className = 'exercise-type-bar';
                bar.style.width = `${percentage}%`;
                
                barContainer.appendChild(bar);
                
                div.appendChild(typeName);
                div.appendChild(frequency);
                div.appendChild(barContainer);
                
                exerciseTypesList.appendChild(div);
            });
            exerciseTypesSection.style.display = 'block';
        } else {
            exerciseTypesSection.style.display = 'none';
        }
    }
}
