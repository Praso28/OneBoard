# 📋 Personal Task Tracker - Project 38

A complete, premium, and self-contained full-stack Personal Task Tracker. It features a robust Python **FastAPI** backend with **SQLite** database persistence and a modern, glassmorphic **Vanilla HTML/CSS/JavaScript** frontend.

---

## 🏗️ System Layout & Architecture

The application is structured for complete independence and out-of-the-box runnability:

```text
workspaces/project_38/
├── main.py              # FastAPI server, SQLite ORM models, and CRUD API endpoints
├── index.html           # Main user interface (semantic HTML5 structure)
├── style.css            # Premium, modern, dark-themed responsive stylesheet
├── app.js               # Client-side routing, data-fetching, and DOM interactions
├── requirements.txt     # Python backend dependencies
└── README.md            # Complete workspace setup and execution guide
```

---

## ⚙️ Configuration & Database Schema

### Backend Server (`main.py`)
- **FastAPI Framework**: Runs a REST API with CORS enabled for seamless local frontend communication.
- **SQLite Database (`tasks.db`)**: Creates a local SQLite database file in the same directory.
- **ORM Model (SQLAlchemy)**:
  - `id`: Auto-incrementing integer (Primary Key)
  - `title`: String (Task Name, Required)
  - `notes`: Text (Optional task metadata)
  - `completed`: Boolean (Task status, default: `False`)
  - `priority`: String (Task priority: High, Medium, Low)

---

## 🚀 Execution Instructions

Follow these step-by-step instructions to set up, run, and verify the application.

### Step 1: Set Up Python Virtual Environment
Navigate to the project workspace directory in your terminal and create a virtual environment:

```bash
# Navigate to workspace
cd f:/D_backup/Work/OneBoard/workspaces/project_38

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows (cmd):
venv\Scripts\activate
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies
Install all required Python packages listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Step 3: Run the FastAPI Backend Server
Start the development server using Uvicorn:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
You will see the startup confirmation, and the database file `tasks.db` will be initialized automatically in the workspace directory.
*API Docs will be available locally at: [http://localhost:8000/docs](http://localhost:8000/docs)*

### Step 4: Open the Frontend Client
Since the frontend client is a pure vanilla static website, you can:
1. Double-click the `index.html` file to open it directly in any modern browser.
2. OR (Recommended) Run a simple static file server to avoid CORS issues:
   ```bash
   # In a new terminal window in the workspace directory:
   python -m http.server 3000
   ```
   Now, open your browser and navigate to: [http://localhost:3000](http://localhost:3000)

---

## 🔍 Verification Flow

1. Open the frontend in the browser. You should see a premium, dark-themed dashboard.
2. Add a new task:
   - Fill in the **Task Title** (e.g., "Implement database tests").
   - Fill in the **Notes** (e.g., "Use SQLite and verify CRUD functions").
   - Click **Create Task**.
3. Verify that the task immediately renders in the **Task List** below, fetching live data from the FastAPI backend.
4. Toggle completion status:
   - Click the **✅ Complete** button on the task.
   - Verify that the card opacity reduces and the title is struck through.
   - Refresh the page to verify that the completed status persists in the database.
