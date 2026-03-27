# Resume Analyzer

Simple full-stack app for comparing a resume against a job description.

## Structure

```text
resume-analyzer/
+-- backend/
+-- frontend/
+-- data/
+-- requirements.txt
```

## Backend

Run:

```bash
cd backend
python app.py
```

The Flask API runs on `http://localhost:5000`.

Endpoints:

- `GET /api/health`
- `POST /api/analyze`

## Frontend

Run:

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server runs on `http://localhost:3000`.

Optional env var:

```bash
VITE_API_BASE_URL=http://localhost:5000
```

## Example test data

- Sample resume: `data/sample_resume.txt`
- Sample job descriptions: `data/job_descriptions.txt`

## Install dependencies

```bash
pip install -r requirements.txt
cd frontend
npm install
```
