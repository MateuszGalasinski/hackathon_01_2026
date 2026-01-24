// Auth Utilities (same as bingo.js)
const AUTH_STORAGE_KEY = 'mystery_bingo_user_id';

function getUserId() {
    return localStorage.getItem(AUTH_STORAGE_KEY);
}

function isLoggedIn() {
    return getUserId() !== null;
}

function clearUserId() {
    localStorage.removeItem(AUTH_STORAGE_KEY);
}

// Validate session with backend
async function validateSession() {
    const userId = getUserId();
    if (!userId) {
        return { valid: false };
    }
    
    try {
        const response = await fetch(`/api/auth/validate/${userId}`);
        if (!response.ok) {
            return { valid: false };
        }
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Session validation error:', error);
        return { valid: false };
    }
}

// State
let currentSize = 16; // Default 4x4
let existingChallenge = null;

// Initialize page
async function initializePage() {
    if (!isLoggedIn()) {
        showLoginRequired();
        return;
    }
    
    // Validate session with backend
    const validation = await validateSession();
    
    if (!validation.valid) {
        clearUserId();
        showLoginRequired();
        return;
    }
    
    // Valid session - show challenge form
    document.getElementById('username').textContent = validation.username;
    document.getElementById('userInfoHeader').style.display = 'flex';
    showChallengeForm();
    
    // Load existing challenge if any
    await loadExistingChallenge();
}

function showLoginRequired() {
    document.getElementById('loginRequired').style.display = 'block';
    document.getElementById('challengeContainer').style.display = 'none';
    document.getElementById('shareLinkContainer').style.display = 'none';
    document.getElementById('userInfoHeader').style.display = 'none';
}

function showChallengeForm() {
    document.getElementById('loginRequired').style.display = 'none';
    document.getElementById('challengeContainer').style.display = 'block';
    document.getElementById('shareLinkContainer').style.display = 'none';
    generateSquaresForms(currentSize);
}

function showShareLink(shareUrl) {
    document.getElementById('loginRequired').style.display = 'none';
    document.getElementById('challengeContainer').style.display = 'none';
    document.getElementById('shareLinkContainer').style.display = 'block';
    
    // Build full URL
    const fullUrl = window.location.origin + shareUrl;
    document.getElementById('shareLinkInput').value = fullUrl;
}

// Load existing challenge for editing
async function loadExistingChallenge() {
    const userId = getUserId();
    if (!userId) return;
    
    try {
        const response = await fetch(`/api/bingo/shared/mine/${userId}`);
        
        if (response.status === 404) {
            // No existing challenge - that's fine
            existingChallenge = null;
            document.getElementById('pageTitle').textContent = 'Create Your Challenge';
            document.getElementById('deleteBtn').style.display = 'none';
            return;
        }
        
        if (!response.ok) {
            throw new Error('Failed to load existing challenge');
        }
        
        existingChallenge = await response.json();
        
        // Update UI for editing mode
        document.getElementById('pageTitle').textContent = 'Edit Your Challenge';
        document.getElementById('deleteBtn').style.display = 'inline-block';
        
        // Set size and regenerate form
        currentSize = existingChallenge.size;
        document.getElementById('bingoSize').value = currentSize;
        generateSquaresForms(currentSize);
        
        // Populate squares with existing data
        existingChallenge.squares.forEach((square, index) => {
            const taskInput = document.getElementById(`task-${index}`);
            const clueInput = document.getElementById(`clue-${index}`);
            const criteriaInput = document.getElementById(`criteria-${index}`);
            const pointsInput = document.getElementById(`points-${index}`);
            
            if (taskInput) taskInput.value = square.task;
            if (clueInput) clueInput.value = square.clue;
            if (criteriaInput) criteriaInput.value = square.completion_criteria;
            if (pointsInput) pointsInput.value = square.points;
        });
        
    } catch (error) {
        console.error('Error loading existing challenge:', error);
    }
}

// Generate form fields for each square
function generateSquaresForms(size) {
    const container = document.getElementById('squaresContainer');
    container.innerHTML = '';
    
    for (let i = 0; i < size; i++) {
        const squareForm = document.createElement('div');
        squareForm.className = 'square-form';
        squareForm.innerHTML = `
            <div class="square-form-header">
                <h3>Task ${i + 1}</h3>
            </div>
            <div class="form-group">
                <label for="task-${i}">Task Description <span class="required">*</span></label>
                <input type="text" id="task-${i}" name="task-${i}" maxlength="500" placeholder="e.g., Run 5km without breaks" required>
                <div class="char-count"><span id="task-${i}-count">0</span>/500</div>
            </div>
            <div class="form-group">
                <label for="clue-${i}">Clue <span class="required">*</span></label>
                <input type="text" id="clue-${i}" name="clue-${i}" maxlength="200" placeholder="e.g., Endurance cardio challenge" required>
                <div class="char-count"><span id="clue-${i}-count">0</span>/200</div>
            </div>
            <div class="form-group">
                <label for="criteria-${i}">Completion Criteria <span class="required">*</span></label>
                <textarea id="criteria-${i}" name="criteria-${i}" maxlength="500" placeholder="Describe how to verify this task is complete. Be specific about distance, duration, reps, etc." required></textarea>
                <div class="char-count"><span id="criteria-${i}-count">0</span>/500</div>
            </div>
            <div class="form-group">
                <label for="points-${i}">Points</label>
                <input type="number" id="points-${i}" name="points-${i}" min="1" max="100" value="10">
            </div>
        `;
        container.appendChild(squareForm);
        
        // Add character count listeners
        addCharCountListener(`task-${i}`, 500);
        addCharCountListener(`clue-${i}`, 200);
        addCharCountListener(`criteria-${i}`, 500);
    }
}

function addCharCountListener(inputId, maxLength) {
    const input = document.getElementById(inputId);
    const countSpan = document.getElementById(`${inputId}-count`);
    
    if (input && countSpan) {
        input.addEventListener('input', () => {
            const count = input.value.length;
            countSpan.textContent = count;
            
            if (count > maxLength * 0.9) {
                countSpan.parentElement.classList.add('warning');
            } else {
                countSpan.parentElement.classList.remove('warning');
            }
        });
    }
}

// Handle size change
function handleSizeChange() {
    const newSize = parseInt(document.getElementById('bingoSize').value);
    
    if (newSize !== currentSize) {
        // Confirm if user has entered data
        const hasData = checkForEnteredData();
        
        if (hasData) {
            if (!confirm('Changing the size will clear your current entries. Continue?')) {
                document.getElementById('bingoSize').value = currentSize;
                return;
            }
        }
        
        currentSize = newSize;
        generateSquaresForms(currentSize);
    }
}

function checkForEnteredData() {
    for (let i = 0; i < currentSize; i++) {
        const task = document.getElementById(`task-${i}`)?.value?.trim();
        const clue = document.getElementById(`clue-${i}`)?.value?.trim();
        const criteria = document.getElementById(`criteria-${i}`)?.value?.trim();
        
        if (task || clue || criteria) {
            return true;
        }
    }
    return false;
}

// Validate form
function validateForm() {
    const size = parseInt(document.getElementById('bingoSize').value);
    const squares = [];
    
    for (let i = 0; i < size; i++) {
        const task = document.getElementById(`task-${i}`)?.value?.trim();
        const clue = document.getElementById(`clue-${i}`)?.value?.trim();
        const criteria = document.getElementById(`criteria-${i}`)?.value?.trim();
        const points = parseInt(document.getElementById(`points-${i}`)?.value) || 10;
        
        if (!task) {
            throw new Error(`Task ${i + 1}: Task description is required`);
        }
        if (task.length > 500) {
            throw new Error(`Task ${i + 1}: Task description must be 500 characters or less`);
        }
        
        if (!clue) {
            throw new Error(`Task ${i + 1}: Clue is required`);
        }
        if (clue.length > 200) {
            throw new Error(`Task ${i + 1}: Clue must be 200 characters or less`);
        }
        
        if (!criteria) {
            throw new Error(`Task ${i + 1}: Completion criteria is required`);
        }
        if (criteria.length > 500) {
            throw new Error(`Task ${i + 1}: Completion criteria must be 500 characters or less`);
        }
        
        squares.push({
            square_id: i,
            task: task,
            clue: clue,
            completion_criteria: criteria,
            points: points
        });
    }
    
    return { size, squares };
}

// Save challenge
async function saveChallenge() {
    const userId = getUserId();
    if (!userId) {
        showLoginRequired();
        return;
    }
    
    const saveBtn = document.getElementById('saveBtn');
    const messageDiv = document.getElementById('formMessage');
    
    saveBtn.disabled = true;
    saveBtn.textContent = 'Saving...';
    messageDiv.style.display = 'none';
    
    try {
        const data = validateForm();
        
        const response = await fetch(`/api/bingo/shared/${userId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Failed to save challenge' }));
            throw new Error(errorData.detail || 'Failed to save challenge');
        }
        
        const result = await response.json();
        
        // Show share link
        showShareLink(result.share_url);
        
    } catch (error) {
        console.error('Error saving challenge:', error);
        messageDiv.textContent = error.message || 'Failed to save challenge. Please try again.';
        messageDiv.className = 'message error';
        messageDiv.style.display = 'block';
    } finally {
        saveBtn.disabled = false;
        saveBtn.textContent = 'Save & Share';
    }
}

// Delete challenge
async function deleteChallenge() {
    const userId = getUserId();
    if (!userId) return;
    
    const confirmDeleteBtn = document.getElementById('confirmDeleteBtn');
    confirmDeleteBtn.disabled = true;
    confirmDeleteBtn.textContent = 'Deleting...';
    
    try {
        const response = await fetch(`/api/bingo/shared/${userId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Failed to delete challenge' }));
            throw new Error(errorData.detail || 'Failed to delete challenge');
        }
        
        // Close modal and reset form
        closeDeleteModal();
        existingChallenge = null;
        document.getElementById('pageTitle').textContent = 'Create Your Challenge';
        document.getElementById('deleteBtn').style.display = 'none';
        generateSquaresForms(currentSize);
        
        // Show success message
        const messageDiv = document.getElementById('formMessage');
        messageDiv.textContent = 'Challenge deleted successfully.';
        messageDiv.className = 'message success';
        messageDiv.style.display = 'block';
        
    } catch (error) {
        console.error('Error deleting challenge:', error);
        alert(error.message || 'Failed to delete challenge. Please try again.');
    } finally {
        confirmDeleteBtn.disabled = false;
        confirmDeleteBtn.textContent = 'Delete';
    }
}

// Copy link to clipboard
async function copyShareLink() {
    const linkInput = document.getElementById('shareLinkInput');
    const copyMessage = document.getElementById('copyMessage');
    
    try {
        await navigator.clipboard.writeText(linkInput.value);
        copyMessage.style.display = 'block';
        setTimeout(() => {
            copyMessage.style.display = 'none';
        }, 2000);
    } catch (error) {
        // Fallback for older browsers
        linkInput.select();
        document.execCommand('copy');
        copyMessage.style.display = 'block';
        setTimeout(() => {
            copyMessage.style.display = 'none';
        }, 2000);
    }
}

// Modal functions
function openDeleteModal() {
    document.getElementById('deleteModal').style.display = 'block';
}

function closeDeleteModal() {
    document.getElementById('deleteModal').style.display = 'none';
}

// Handle logout
function handleLogout() {
    clearUserId();
    window.location.href = '/';
}

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
    initializePage();
    
    // Size change
    document.getElementById('bingoSize').addEventListener('change', handleSizeChange);
    
    // Save button
    document.getElementById('saveBtn').addEventListener('click', saveChallenge);
    
    // Delete button
    document.getElementById('deleteBtn').addEventListener('click', openDeleteModal);
    
    // Copy link button
    document.getElementById('copyLinkBtn').addEventListener('click', copyShareLink);
    
    // Edit challenge button (from share view)
    document.getElementById('editChallengeBtn').addEventListener('click', () => {
        showChallengeForm();
        loadExistingChallenge();
    });
    
    // Delete modal handlers
    document.getElementById('closeDeleteModalBtn').addEventListener('click', closeDeleteModal);
    document.getElementById('cancelDeleteBtn').addEventListener('click', closeDeleteModal);
    document.getElementById('confirmDeleteBtn').addEventListener('click', deleteChallenge);
    
    // Close modal on outside click
    document.getElementById('deleteModal').addEventListener('click', (e) => {
        if (e.target === document.getElementById('deleteModal')) {
            closeDeleteModal();
        }
    });
    
    // Logout button
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
});
