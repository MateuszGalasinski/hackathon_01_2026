// Auth Utilities
const AUTH_STORAGE_KEY = 'mystery_bingo_user_id';
const CURRENT_MONTH = new Date().toISOString().slice(0, 7); // Format: YYYY-MM

// Get user_id from localStorage
function getUserId() {
    return localStorage.getItem(AUTH_STORAGE_KEY);
}

// Check if user is logged in
function isLoggedIn() {
    return getUserId() !== null;
}

// Set user_id in localStorage
function setUserId(userId) {
    localStorage.setItem(AUTH_STORAGE_KEY, userId);
}

// Clear user_id from localStorage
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

// Show login form, hide bingo card
function showLoginForm() {
    document.getElementById('loginContainer').style.display = 'block';
    document.getElementById('bingoContainer').style.display = 'none';
    document.getElementById('userInfoHeader').style.display = 'none';
}

// Show bingo card, hide login form
function showBingoCard() {
    document.getElementById('loginContainer').style.display = 'none';
    document.getElementById('bingoContainer').style.display = 'block';
    document.getElementById('userInfoHeader').style.display = 'flex';
}

// Handle login form submission
async function handleLogin(event) {
    event.preventDefault();
    
    const usernameInput = document.getElementById('loginUsername');
    const passwordInput = document.getElementById('loginPassword');
    const loginBtn = document.getElementById('loginBtn');
    const errorDiv = document.getElementById('loginError');
    
    const username = usernameInput.value.trim();
    const password = passwordInput.value;
    
    // Validate inputs
    if (!username) {
        showLoginError('Please enter a username');
        return;
    }
    if (!password) {
        showLoginError('Please enter a password');
        return;
    }
    
    // Disable button during login
    loginBtn.disabled = true;
    loginBtn.textContent = 'Logging in...';
    errorDiv.style.display = 'none';
    
    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Login failed' }));
            throw new Error(errorData.detail || 'Login failed');
        }
        
        const data = await response.json();
        
        // Store user_id in localStorage
        setUserId(data.user_id);
        
        // Update UI
        document.getElementById('username').textContent = data.username;
        showBingoCard();
        
        // Load bingo card
        await loadBingoCard();
        
        // Clear form
        usernameInput.value = '';
        passwordInput.value = '';
        
    } catch (error) {
        console.error('Login error:', error);
        showLoginError(error.message || 'Unable to login. Please try again.');
    } finally {
        loginBtn.disabled = false;
        loginBtn.textContent = 'Login';
    }
}

// Show login error message
function showLoginError(message) {
    const errorDiv = document.getElementById('loginError');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}

// Handle logout
function handleLogout() {
    clearUserId();
    showLoginForm();
    
    // Clear any displayed data
    document.getElementById('bingoGrid').innerHTML = '';
    document.getElementById('totalPoints').textContent = '0';
    document.getElementById('username').textContent = 'Loading...';
}

// Initialize page - check session and show appropriate view
async function initializePage() {
    if (!isLoggedIn()) {
        showLoginForm();
        return;
    }
    
    // Validate session with backend
    const validation = await validateSession();
    
    if (!validation.valid) {
        // Invalid session - clear and show login
        clearUserId();
        showLoginForm();
        return;
    }
    
    // Valid session - show bingo card
    document.getElementById('username').textContent = validation.username;
    showBingoCard();
    await loadBingoCard();
    
    // Check for challenge in URL after bingo card is loaded
    await checkForChallengeInUrl();
}

async function loadBingoCard() {
    const userId = getUserId();
    if (!userId) {
        showLoginForm();
        return;
    }
    
    try {
        // Load bingo card
        const response = await fetch(`/api/users/${userId}/bingo/${CURRENT_MONTH}`);
        if (!response.ok) {
            if (response.status === 404) {
                // User might have been deleted - clear session
                clearUserId();
                showLoginForm();
                return;
            }
            throw new Error('Failed to load bingo card');
        }

        const bingoCard = await response.json();
        displayBingoCard(bingoCard);
    } catch (error) {
        console.error('Error loading bingo card:', error);
        document.getElementById('bingoGrid').innerHTML = 
            '<p style="text-align: center; color: red;">Error loading bingo card. Please refresh the page.</p>';
    }
}

function displayBingoCard(bingoCard) {
    const grid = document.getElementById('bingoGrid');
    grid.innerHTML = '';

    // Calculate grid size from number of squares (assuming square grid)
    const numSquares = bingoCard.squares.length;
    const gridSize = Math.sqrt(numSquares);
    
    // Set grid columns dynamically to create a square grid
    grid.style.gridTemplateColumns = `repeat(${gridSize}, 1fr)`;

    // Update total points
    document.getElementById('totalPoints').textContent = bingoCard.total_points || 0;
    
    // Update attribution
    const attribution = document.getElementById('bingoAttribution');
    if (attribution) {
        const createdBy = bingoCard.created_by || 'SportsAI';
        attribution.textContent = `Created by ${createdBy}`;
    }

    // Create squares
    bingoCard.squares.forEach(square => {
        const squareElement = document.createElement('div');
        squareElement.className = 'bingo-square';
        
        if (square.is_completed) {
            squareElement.classList.add('completed');
        }

        // Get clue count
        const clueCount = square.purchased_clues ? square.purchased_clues.length : 0;
        const clueBadge = clueCount > 0 ? `<div class="clue-badge">${clueCount} clue${clueCount !== 1 ? 's' : ''}</div>` : '';

        squareElement.innerHTML = `
            <div class="square-id">#${square.square_id}</div>
            <div class="square-content">${square.clue || '?'}</div>
            <div class="square-points">${square.points} pts</div>
            ${clueBadge}
        `;

        // Add click handler to open task modal
        squareElement.addEventListener('click', () => {
            openTaskModal(square.square_id);
        });

        grid.appendChild(squareElement);
    });
}

async function regenerateBingoCard() {
    const userId = getUserId();
    if (!userId) {
        showLoginForm();
        return;
    }
    
    const button = document.getElementById('regenerateButton');
    const messageDiv = document.getElementById('regenerateMessage');
    
    // Disable button and show loading state
    button.disabled = true;
    button.textContent = 'Generating...';
    messageDiv.style.display = 'none';
    messageDiv.className = 'regenerate-message';
    
    try {
        // Call regenerate endpoint
        const response = await fetch(
            `/api/users/${userId}/bingo/${CURRENT_MONTH}/regenerate`,
            {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            }
        );
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        const newBingoCard = await response.json();
        
        // Update UI with new card
        displayBingoCard(newBingoCard);
        
        // Show success message (optional, brief)
        messageDiv.textContent = 'New bingo card generated!';
        messageDiv.className = 'regenerate-message success';
        messageDiv.style.display = 'block';
        
        // Auto-dismiss success message after 3 seconds
        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 3000);
        
    } catch (error) {
        console.error('Error regenerating bingo card:', error);
        
        // Show error message
        messageDiv.textContent = 'Failed to regenerate bingo card. Please try again.';
        messageDiv.className = 'regenerate-message error';
        messageDiv.style.display = 'block';
        
        // Auto-dismiss error message after 5 seconds
        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 5000);
    } finally {
        // Re-enable button
        button.disabled = false;
        button.textContent = 'Regenerate Bingo';
    }
}

// Task Modal Functions
let currentSquareId = null;

async function openTaskModal(squareId) {
    currentSquareId = squareId;
    const modal = document.getElementById('taskModal');
    if (!modal) {
        console.error('Task modal not found');
        return;
    }
    
    modal.style.display = 'block';
    await loadTaskClues(squareId);
}

function closeTaskModal() {
    const modal = document.getElementById('taskModal');
    if (modal) {
        modal.style.display = 'none';
    }
    currentSquareId = null;
}

async function loadTaskClues(squareId) {
    const userId = getUserId();
    if (!userId) {
        showLoginForm();
        return;
    }
    
    const cluesList = document.getElementById('cluesList');
    const freeClueBtn = document.getElementById('freeClueBtn');
    const purchaseClueBtn = document.getElementById('purchaseClueBtn');
    const userPointsDisplay = document.getElementById('userPointsDisplay');
    const clueCountDisplay = document.getElementById('clueCountDisplay');
    
    // Show loading state
    cluesList.innerHTML = '<li class="loading">Loading clues...</li>';
    freeClueBtn.disabled = true;
    purchaseClueBtn.disabled = true;
    
    try {
        const response = await fetch(
            `/api/users/${userId}/bingo/${CURRENT_MONTH}/tasks/${squareId}/clues`
        );
        
        if (!response.ok) {
            throw new Error('Failed to load clues');
        }
        
        const data = await response.json();
        
        // Update clue list
        if (data.clues && data.clues.length > 0) {
            cluesList.innerHTML = data.clues.map((clue, index) => 
                `<li class="clue-item">${index + 1}. ${clue}</li>`
            ).join('');
        } else {
            cluesList.innerHTML = '<li class="empty-state">No clues yet. Claim your free daily clue or purchase one to get started!</li>';
        }
        
        // Update clue count
        clueCountDisplay.textContent = `${data.clue_count}/${MAX_CLUES_PER_TASK} clues`;
        
        // Update user points
        userPointsDisplay.textContent = data.user_points;
        
        // Update button states
        freeClueBtn.disabled = !data.can_claim_free || data.clue_count >= MAX_CLUES_PER_TASK;
        if (!data.can_claim_free) {
            freeClueBtn.textContent = data.next_free_clue_available 
                ? `Available ${new Date(data.next_free_clue_available).toLocaleDateString()}`
                : 'Claimed today';
        } else {
            freeClueBtn.textContent = 'Get Free Clue';
        }
        
        purchaseClueBtn.disabled = !data.can_purchase;
        if (!data.can_purchase) {
            if (data.clue_count >= MAX_CLUES_PER_TASK) {
                purchaseClueBtn.textContent = 'Maximum reached';
            } else if (data.user_points < CLUE_PRICE) {
                purchaseClueBtn.textContent = `Need ${CLUE_PRICE} points`;
            }
        } else {
            purchaseClueBtn.textContent = `Buy Clue (${CLUE_PRICE} points)`;
        }
        
    } catch (error) {
        console.error('Error loading clues:', error);
        cluesList.innerHTML = '<li class="error">Failed to load clues. Please try again.</li>';
    }
}

async function claimFreeClue() {
    const userId = getUserId();
    if (!userId || !currentSquareId) return;
    
    const freeClueBtn = document.getElementById('freeClueBtn');
    const originalText = freeClueBtn.textContent;
    freeClueBtn.disabled = true;
    freeClueBtn.textContent = 'Generating...';
    
    try {
        const response = await fetch(
            `/api/users/${userId}/bingo/${CURRENT_MONTH}/tasks/${currentSquareId}/clues/free`,
            { method: 'POST' }
        );
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(errorData.detail || 'Failed to claim free clue');
        }
        
        const data = await response.json();
        
        // Reload clues to show new clue
        await loadTaskClues(currentSquareId);
        
        // Reload bingo card to update clue count badge
        await loadBingoCard();
        
        // Show success message
        showModalMessage('Free clue claimed successfully!', 'success');
        
    } catch (error) {
        console.error('Error claiming free clue:', error);
        showModalMessage(error.message || 'Failed to claim free clue. Please try again.', 'error');
        freeClueBtn.textContent = originalText;
    } finally {
        // Button state will be updated by loadTaskClues
    }
}

async function purchaseClue() {
    const userId = getUserId();
    if (!userId || !currentSquareId) return;
    
    const purchaseClueBtn = document.getElementById('purchaseClueBtn');
    const originalText = purchaseClueBtn.textContent;
    purchaseClueBtn.disabled = true;
    purchaseClueBtn.textContent = 'Purchasing...';
    
    try {
        const response = await fetch(
            `/api/users/${userId}/bingo/${CURRENT_MONTH}/tasks/${currentSquareId}/clues/purchase`,
            { method: 'POST' }
        );
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(errorData.detail || 'Failed to purchase clue');
        }
        
        const data = await response.json();
        
        // Reload clues to show new clue
        await loadTaskClues(currentSquareId);
        
        // Reload bingo card to update clue count badge
        await loadBingoCard();
        
        // Show success message
        showModalMessage(`Clue purchased! ${data.points_remaining} points remaining.`, 'success');
        
    } catch (error) {
        console.error('Error purchasing clue:', error);
        showModalMessage(error.message || 'Failed to purchase clue. Please try again.', 'error');
        purchaseClueBtn.textContent = originalText;
    } finally {
        // Button state will be updated by loadTaskClues
    }
}

function showModalMessage(message, type) {
    const messageDiv = document.getElementById('modalMessage');
    if (!messageDiv) return;
    
    messageDiv.textContent = message;
    messageDiv.className = `modal-message ${type}`;
    messageDiv.style.display = 'block';
    
    // Auto-dismiss after 3 seconds
    setTimeout(() => {
        messageDiv.style.display = 'none';
    }, 3000);
}

// Constants
const CLUE_PRICE = 10;
const MAX_CLUES_PER_TASK = 5;

// Challenge acceptance state
let pendingChallengeShareId = null;

// Extract share_id from challenge link or URL
function extractShareId(input) {
    if (!input) return null;
    
    // Try to parse as URL
    try {
        const url = new URL(input, window.location.origin);
        const challengeParam = url.searchParams.get('challenge');
        if (challengeParam) return challengeParam;
    } catch (e) {
        // Not a valid URL, might be just the share_id
    }
    
    // Check if it looks like a UUID
    const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
    if (uuidRegex.test(input.trim())) {
        return input.trim();
    }
    
    // Try to extract UUID from anywhere in the string
    const uuidMatch = input.match(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i);
    if (uuidMatch) {
        return uuidMatch[0];
    }
    
    return null;
}

// Check URL for challenge parameter on page load
async function checkForChallengeInUrl() {
    const urlParams = new URLSearchParams(window.location.search);
    const challengeId = urlParams.get('challenge');
    
    if (challengeId && isLoggedIn()) {
        // Remove the challenge parameter from URL to prevent re-triggering
        const newUrl = new URL(window.location.href);
        newUrl.searchParams.delete('challenge');
        window.history.replaceState({}, document.title, newUrl.pathname + newUrl.search);
        
        // Show the challenge preview
        await showChallengePreview(challengeId);
    }
}

// Handle accept challenge button click
async function handleAcceptChallenge() {
    const linkInput = document.getElementById('challengeLinkInput');
    const errorDiv = document.getElementById('challengeError');
    
    const input = linkInput.value.trim();
    
    if (!input) {
        showChallengeError('Please paste a challenge link');
        return;
    }
    
    const shareId = extractShareId(input);
    
    if (!shareId) {
        showChallengeError('Invalid challenge link format');
        return;
    }
    
    // Hide error
    errorDiv.style.display = 'none';
    
    // Show preview
    await showChallengePreview(shareId);
}

function showChallengeError(message) {
    const errorDiv = document.getElementById('challengeError');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}

// Show challenge preview modal
async function showChallengePreview(shareId) {
    const modal = document.getElementById('challengePreviewModal');
    const creatorSpan = document.getElementById('challengeCreator');
    const sizeSpan = document.getElementById('challengeSize');
    const tasksList = document.getElementById('challengeTasksList');
    const confirmBtn = document.getElementById('confirmAcceptBtn');
    
    // Reset and show loading state
    creatorSpan.textContent = 'Loading...';
    sizeSpan.textContent = 'Loading...';
    tasksList.innerHTML = '<li>Loading tasks...</li>';
    confirmBtn.disabled = true;
    modal.style.display = 'block';
    
    try {
        const response = await fetch(`/api/bingo/shared/${shareId}`);
        
        if (!response.ok) {
            if (response.status === 404) {
                throw new Error('This challenge no longer exists');
            }
            throw new Error('Failed to load challenge');
        }
        
        const challenge = await response.json();
        
        // Store the share_id for confirmation
        pendingChallengeShareId = shareId;
        
        // Display challenge info
        creatorSpan.textContent = challenge.creator_username;
        
        const gridSize = Math.sqrt(challenge.size);
        sizeSpan.textContent = `${gridSize}x${gridSize} (${challenge.size} tasks)`;
        
        // Display clues only (tasks are hidden until accepted)
        tasksList.innerHTML = '';
        challenge.squares.forEach(square => {
            const li = document.createElement('li');
            li.textContent = square.clue;
            tasksList.appendChild(li);
        });
        
        confirmBtn.disabled = false;
        
    } catch (error) {
        console.error('Error loading challenge:', error);
        creatorSpan.textContent = 'Error';
        sizeSpan.textContent = '-';
        tasksList.innerHTML = `<li class="error">${error.message || 'Failed to load challenge'}</li>`;
        confirmBtn.disabled = true;
    }
}

// Close challenge preview modal
function closeChallengePreviewModal() {
    document.getElementById('challengePreviewModal').style.display = 'none';
    pendingChallengeShareId = null;
}

// Confirm and accept the challenge
async function confirmAcceptChallenge() {
    if (!pendingChallengeShareId) return;
    
    const userId = getUserId();
    if (!userId) {
        showLoginForm();
        return;
    }
    
    const confirmBtn = document.getElementById('confirmAcceptBtn');
    confirmBtn.disabled = true;
    confirmBtn.textContent = 'Accepting...';
    
    try {
        const response = await fetch(`/api/bingo/accept/${userId}/${pendingChallengeShareId}`, {
            method: 'POST'
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Failed to accept challenge' }));
            throw new Error(errorData.detail || 'Failed to accept challenge');
        }
        
        const result = await response.json();
        
        // Close modal
        closeChallengePreviewModal();
        
        // Clear the input
        document.getElementById('challengeLinkInput').value = '';
        
        // Reload the bingo card to show the new one
        await loadBingoCard();
        
        // Show success message
        const messageDiv = document.getElementById('regenerateMessage');
        messageDiv.textContent = result.message || 'Challenge accepted!';
        messageDiv.className = 'regenerate-message success';
        messageDiv.style.display = 'block';
        
        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 5000);
        
    } catch (error) {
        console.error('Error accepting challenge:', error);
        alert(error.message || 'Failed to accept challenge. Please try again.');
    } finally {
        confirmBtn.disabled = false;
        confirmBtn.textContent = 'Accept';
    }
}

// Initialize page when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    // Initialize page (check session)
    initializePage();
    
    // Attach login form handler
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
    
    // Attach logout button handler
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }
    
    // Attach regenerate button click handler
    const regenerateButton = document.getElementById('regenerateButton');
    if (regenerateButton) {
        regenerateButton.addEventListener('click', regenerateBingoCard);
    }
    
    // Attach modal close handlers
    const closeModalBtn = document.getElementById('closeModalBtn');
    if (closeModalBtn) {
        closeModalBtn.addEventListener('click', closeTaskModal);
    }
    
    const taskModal = document.getElementById('taskModal');
    if (taskModal) {
        taskModal.addEventListener('click', (e) => {
            if (e.target === taskModal) {
                closeTaskModal();
            }
        });
    }
    
    // Attach clue action button handlers
    const freeClueBtn = document.getElementById('freeClueBtn');
    if (freeClueBtn) {
        freeClueBtn.addEventListener('click', claimFreeClue);
    }
    
    const purchaseClueBtn = document.getElementById('purchaseClueBtn');
    if (purchaseClueBtn) {
        purchaseClueBtn.addEventListener('click', purchaseClue);
    }
    
    // Accept challenge button
    const acceptChallengeBtn = document.getElementById('acceptChallengeBtn');
    if (acceptChallengeBtn) {
        acceptChallengeBtn.addEventListener('click', handleAcceptChallenge);
    }
    
    // Challenge link input - allow Enter key to submit
    const challengeLinkInput = document.getElementById('challengeLinkInput');
    if (challengeLinkInput) {
        challengeLinkInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                handleAcceptChallenge();
            }
        });
    }
    
    // Challenge preview modal handlers
    const closeChallengeModalBtn = document.getElementById('closeChallengeModalBtn');
    if (closeChallengeModalBtn) {
        closeChallengeModalBtn.addEventListener('click', closeChallengePreviewModal);
    }
    
    const cancelAcceptBtn = document.getElementById('cancelAcceptBtn');
    if (cancelAcceptBtn) {
        cancelAcceptBtn.addEventListener('click', closeChallengePreviewModal);
    }
    
    const confirmAcceptBtn = document.getElementById('confirmAcceptBtn');
    if (confirmAcceptBtn) {
        confirmAcceptBtn.addEventListener('click', confirmAcceptChallenge);
    }
    
    // Close modal on outside click
    const challengePreviewModal = document.getElementById('challengePreviewModal');
    if (challengePreviewModal) {
        challengePreviewModal.addEventListener('click', (e) => {
            if (e.target === challengePreviewModal) {
                closeChallengePreviewModal();
            }
        });
    }
});
