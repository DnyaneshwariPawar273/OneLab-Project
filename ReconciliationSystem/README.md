# Transaction Reconciliation System

An end-to-end reconciliation platform to identify discrepancies between expected platform transactions and actual bank settlements.

## Architecture

- **Backend**: Python, FastAPI, Pandas, SQLAlchemy
- **Database**: MySQL
- **Frontend**: React (Vite) + Vanilla CSS

## Setup & Run Local Instances

### 1. Database (MySQL)
Run the `backend/init.sql` script into your local MySQL server.
Alternatively, ensure the `reconciliation_db` is created and data gets seeded.

Set environment variables (optional, fallback to defaults):
```bash
export DB_USER="root"
export DB_PASSWORD="password"
export DB_HOST="localhost"
```

### 2. Backend API
Install dependencies and run the FastAPI server:
```bash
cd backend
python -m venv venv
source venv/Scripts/activate # Windows users
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload
```

The application will be running at `http://127.0.0.1:8000`.

### 3. Frontend Dashboard
```bash
cd frontend
npm install
npm run dev
```

The dashboard will run at `http://localhost:5173`. Open your browser to visualize the exceptions and summaries.

### 4. Tests
Run pytest in the backend directory to test the pandas-based reconciliation core logic:
```bash
cd backend
pytest tests/
```

## Deployment

**Backend (Render/Railway):**
1. Connect your GitHub repository.
2. Root directory: `backend`
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `uvicorn main:app --host 0.0.0.1 --port $PORT`

**Frontend (Vercel/Netlify):**
1. Root directory: `frontend`
2. Build Command: `npm run build`
3. Publish directory: `dist`
4. Be sure to update the fetch API urls to match the deployed backend url instead of `localhost`.
