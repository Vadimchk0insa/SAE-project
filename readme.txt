==== Run frontend === 
cd frontend
npm run dev

==== Run Backend === 
cd backend
source .venv/Scripts/activate
python -m uvicorn main:app --reload --port 8000