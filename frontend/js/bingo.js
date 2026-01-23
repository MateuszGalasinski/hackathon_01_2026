// Hardcoded user for now
const HARDCODED_USER_ID = "gym_bro_001";
const CURRENT_MONTH = new Date().toISOString().slice(0, 7); // Format: YYYY-MM

async function loadBingoCard() {
    try {
        // Load user info
        const userResponse = await fetch(`/api/users/${HARDCODED_USER_ID}`);
        if (userResponse.ok) {
            const userData = await userResponse.json();
            document.getElementById('username').textContent = userData.username;
        }

        // Load bingo card
        const response = await fetch(`/api/users/${HARDCODED_USER_ID}/bingo/${CURRENT_MONTH}`);
        if (!response.ok) {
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
            `/api/users/${HARDCODED_USER_ID}/bingo/${CURRENT_MONTH}/regenerate`,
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
            `/api/users/${HARDCODED_USER_ID}/bingo/${CURRENT_MONTH}/tasks/${squareId}/clues`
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
    if (!currentSquareId) return;
    
    const freeClueBtn = document.getElementById('freeClueBtn');
    const originalText = freeClueBtn.textContent;
    freeClueBtn.disabled = true;
    freeClueBtn.textContent = 'Generating...';
    
    try {
        const response = await fetch(
            `/api/users/${HARDCODED_USER_ID}/bingo/${CURRENT_MONTH}/tasks/${currentSquareId}/clues/free`,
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
    if (!currentSquareId) return;
    
    const purchaseClueBtn = document.getElementById('purchaseClueBtn');
    const originalText = purchaseClueBtn.textContent;
    purchaseClueBtn.disabled = true;
    purchaseClueBtn.textContent = 'Purchasing...';
    
    try {
        const response = await fetch(
            `/api/users/${HARDCODED_USER_ID}/bingo/${CURRENT_MONTH}/tasks/${currentSquareId}/clues/purchase`,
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
const CLUE_PRICE = 100;
const MAX_CLUES_PER_TASK = 5;

// Load bingo card when page loads
document.addEventListener('DOMContentLoaded', () => {
    loadBingoCard();
    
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
});
