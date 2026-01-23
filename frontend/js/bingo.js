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

    // Update total points
    document.getElementById('totalPoints').textContent = bingoCard.total_points || 0;

    // Create squares
    bingoCard.squares.forEach(square => {
        const squareElement = document.createElement('div');
        squareElement.className = 'bingo-square';
        
        if (square.is_completed) {
            squareElement.classList.add('completed');
        }

        squareElement.innerHTML = `
            <div class="square-id">#${square.square_id}</div>
            <div class="square-content">${square.clue || '?'}</div>
            <div class="square-points">${square.points} pts</div>
        `;

        grid.appendChild(squareElement);
    });
}

// Load bingo card when page loads
document.addEventListener('DOMContentLoaded', loadBingoCard);
