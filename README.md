# Mystery Gym Bingo

A gamified fitness app that turns your workout routine into a fun mystery game! Complete hidden fitness tasks, earn points, and reveal clues to discover what challenges await you.

![Mystery Bingo Screenshot](screenshot.png)

## Quick Start

### Prerequisites

- Python 3.10+
- MongoDB (via Docker or local installation)
- Google API Key (for AI-powered task generation and verification)

### 1. Start MongoDB

```bash
docker-compose up -d
```

This starts MongoDB on port 27017 and Mongo Express (admin UI) on port 8081.

### 2. Configure Environment

Create a `.env` file in the `backend/` directory:

```env
GOOGLE_API_KEY="your_google_api_key_here"
MONGODB_URL="mongodb://admin:password@localhost:27017/?authSource=admin"
```

### 3. Install Dependencies

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the Application

**From Terminal:**

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**From VS Code:**

1. Open the project in VS Code
2. Go to Run and Debug (Ctrl+Shift+D)
3. Select "Python: FastAPI" from the dropdown
4. Press F5 to start debugging

The app will be available at `http://localhost:8000`

## Docker Deployment

### Quick Start with Docker

The easiest way to run the entire application is using Docker:

1. **Configure Environment**

   Create or edit `backend/.env` file:
   ```env
   GOOGLE_API_KEY="your_google_api_key_here"
   MONGODB_URL="mongodb://admin:password@mongodb:27017/?authSource=admin"
   MONGODB_DATABASE_NAME="hidden_gym_bingo"
   ```

2. **Build and Start**

   Use the provided build script:
   ```bash
   ./build.sh build    # Build Docker images
   ./build.sh up       # Start all containers
   ```

   Or use docker-compose directly:
   ```bash
   docker-compose build
   docker-compose up -d
   ```

3. **Access the Application**

   - Application: `http://localhost:8000`
   - Mongo Express (admin UI): `http://localhost:8081` (login: admin/admin)

### Build Script Commands

The `build.sh` script provides convenient commands:

```bash
./build.sh build      # Build Docker images
./build.sh up         # Start containers
./build.sh down       # Stop containers
./build.sh restart    # Restart containers
./build.sh logs       # View container logs
./build.sh rebuild    # Rebuild from scratch
./build.sh status     # Show container status
./build.sh shell      # Open shell in backend container
./build.sh clean      # Remove all containers and volumes
```

### Docker Services

The `docker-compose.yml` includes:

- **backend**: FastAPI application (port 8000)
- **mongodb**: MongoDB database (port 27017)
- **mongo-express**: Database admin UI (port 8081)

All services are configured with health checks and automatic restarts.

## Kubernetes Deployment (Helm)

### Prerequisites

- Kubernetes cluster (1.19+)
- Helm 3.0+
- kubectl configured to access your cluster
- Container registry with the application image

### Quick Start

1. **Build and Push Docker Image**

   ```bash
   # Build and tag the image
   ./build.sh build v1.0.0
   
   # Tag for your registry
   docker tag mystery-gym-bingo-backend:v1.0.0 your-registry/mystery-gym-bingo-backend:v1.0.0
   
   # Push to registry
   docker push your-registry/mystery-gym-bingo-backend:v1.0.0
   ```

2. **Install with Helm**

   ```bash
   helm install mystery-gym-bingo ./helm/mystery-gym-bingo \
     --set backend.image.repository=your-registry/mystery-gym-bingo-backend \
     --set backend.image.tag=v1.0.0 \
     --set backend.secret.GOOGLE_API_KEY=your-google-api-key \
     --set mongodb.auth.rootPassword=your-secure-password
   ```

3. **Access the Application**

   ```bash
   # Port forward to access locally
   kubectl port-forward svc/mystery-gym-bingo-backend 8000:8000
   ```

   Then visit `http://localhost:8000`

### Configuration

See the [Helm Chart README](./helm/mystery-gym-bingo/README.md) for detailed configuration options, including:
- Using external MongoDB
- Configuring ingress
- Production deployment recommendations
- Scaling and resource management

### Example Production Deployment

```bash
helm install mystery-gym-bingo ./helm/mystery-gym-bingo \
  -f helm/mystery-gym-bingo/values-production.yaml \
  --set backend.image.repository=your-registry/mystery-gym-bingo-backend \
  --set backend.image.tag=v1.0.0 \
  --set backend.secret.GOOGLE_API_KEY=your-google-api-key
```

## How to Use

### Login / Registration

1. Navigate to `http://localhost:8000`
2. Enter a username and password
3. Click "Login"

**Note:** New users are automatically created on first login. The username must be unique. There is no email verification - just pick a username and password to get started immediately.

### Getting Your Bingo Card

There are two ways to get a bingo card:

#### Option 1: Generate a New Bingo (AI-Powered)

After logging in, the app automatically creates a bingo card for the current month. Click **"Regenerate Bingo"** to get a fresh set of AI-generated fitness tasks personalized to your profile.

The bingo card is a grid (default 2x2, configurable up to 6x6) where each square contains a hidden fitness task. You only see clues initially - complete tasks to reveal them!

#### Option 2: Accept a Challenge Link

Someone can create a custom bingo challenge and share a link with you:

1. Paste the challenge link in the "Accept a Challenge" input field
2. Preview the clues and see who created it
3. Click "Accept" to replace your current bingo with the challenge

**Create Your Own Challenge:** Click "Create Your Own Challenge" to design a custom bingo with your own tasks, clues, and completion criteria.

### Submitting Activities

1. Click **"Submit Activity →"** from the main bingo page
2. Describe what you did in the text area (e.g., "I went for a 5km run this morning")
3. Click "Submit"

The AI verifies your activity against all bingo tasks. If it matches:
- The task is marked as complete
- You earn points for that task
- The full task is revealed

**Q&A Verification:** For complex activities, the AI may ask follow-up questions to clarify before marking tasks complete.

### How Clues Work

Each bingo square starts with just a **clue** - a hint about the hidden task. Click any square to manage clues:

**Getting More Clues:**
- **Free Daily Clue:** You get 1 free clue per day (resets at midnight UTC)
- **Purchase Clues:** Spend 10 points to buy additional clues
- **Maximum Clues:** Up to 5 clues per task

Clues progressively reveal more about the task without fully spoiling it. Use them strategically if you're stuck!

### Profile Page (`/profile`)

Access via the **"Profile"** button on the main page.

**Sport Profile:**
Describe your typical fitness activities in free text (up to 400 characters). This helps the AI generate personalized tasks. For example:
- "I do jogging in the morning, usually 5-10km runs"
- "I go to the gym 3x/week, focusing on strength training"
- "I practice yoga and swimming"

**Exploration Rate (0-100%):**
Controls how adventurous your bingo tasks are:
- **0%** = All tasks match your profile (comfortable but predictable)
- **50%** = Half familiar, half new activities (balanced)
- **100%** = All tasks are outside your usual routine (maximum variety)

**View Summary:**
Click "View Summary" to see an AI-generated narrative of your fitness journey based on completed activities.

## Configuration

Environment variables (in `backend/.env`):

| Variable | Default | Description |
|----------|---------|-------------|
| `GOOGLE_API_KEY` | (required) | Google AI API key for Gemini |
| `MONGODB_URL` | `mongodb://admin:password@localhost:27017/?authSource=admin` | MongoDB connection string |
| `MONGODB_DATABASE_NAME` | `hidden_gym_bingo` | Database name |
| `BINGO_CARD_SIZE` | `2` | Grid size (2-6, creates NxN grid) |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model for AI generation |
| `TASK_VERIFICATION_SERVICE` | `mocked` | Use `ai` for real AI verification |

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/endpoints/    # API routes
│   │   │   ├── auth.py       # Login/registration
│   │   │   ├── bingo.py      # Bingo card management
│   │   │   ├── activities.py # Activity submission
│   │   │   ├── clues.py      # Clue purchase/free claims
│   │   │   ├── profile.py    # User profile
│   │   │   ├── shared.py     # Challenge sharing
│   │   │   └── summary.py    # Journey summary
│   │   ├── core/
│   │   │   ├── config.py     # App configuration
│   │   │   └── database.py   # MongoDB connection
│   │   ├── domain/
│   │   │   └── models.py     # Data models
│   │   ├── services/         # Business logic
│   │   └── main.py           # FastAPI app
│   └── requirements.txt
├── frontend/
│   ├── index.html            # Main bingo page
│   ├── submit.html           # Activity submission
│   ├── profile.html          # Profile settings
│   ├── summary.html          # Journey summary
│   ├── create-challenge.html # Create shared bingo
│   ├── css/style.css
│   └── js/                   # Frontend JavaScript
├── docker-compose.yml        # MongoDB setup
└── README.md
```

## Admin Tools

- **Mongo Express:** `http://localhost:8081` (login: admin/admin)
  - Browse database collections
  - View user data, bingo cards, activities
