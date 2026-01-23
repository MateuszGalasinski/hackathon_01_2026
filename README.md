# Hackathon Scaffolding Application

This application provides a ready-to-use foundation for hackathon participants.

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/
│   │   │       ├── health.py
│   │   │       └── materials.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── domain/
│   │   │   └── models.py
│   │   └── main.py
│   ├── requirements.txt
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── index.html
├── .env
├── README.md
```

## Setup

1.  **Clone the repository (if applicable):**

    ```bash
    git clone <repository_url>
    cd k8s-mcp
    ```

2.  **Create a virtual environment and install backend dependencies:**

    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r backend/requirements.txt
    ```

3.  **Create and configure the `.env` file:**

    Create a `.env` file in the project root with your Google API Key:

    ```
    GOOGLE_API_KEY="your_google_api_key_here"
    ```

## Running the Application

1.  **Start the FastAPI backend:**

    ```bash
    cd backend
    uvicorn app.main:app --reload
    ```

    The API will be available at `http://127.0.0.1:8000`.

2.  **Access the Frontend:**

    Open your web browser and navigate to `http://127.0.0.1:8000`.

    Click the "Load Materials" button to fetch and display sample materials from the backend.
