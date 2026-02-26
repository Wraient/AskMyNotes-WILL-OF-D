# 🚀 deployment.md

Hackathon Deployment Guide – AskMyNotes+

Strictly aligned with PRD and plan  
Scope: Single environment (Production) + Local Dev
No Kubernetes. No microservices. Simple setup only.

---

# 1️⃣ Architecture Overview (Production)

Frontend (Vercel)
→ Backend (Azure App Service – Linux)
→ Supabase (Postgres + pgvector + Storage)
→ Azure OpenAI

Single backend instance.
Single Supabase project.
Single Azure OpenAI resource.

---

# 2️⃣ Frontend Deployment – Vercel

## Setup

1. Push frontend code to GitHub.
2. Login to Vercel.
3. Import GitHub repository.
4. Framework preset: **Next.js**.
5. Root directory: `/frontend` (if monorepo).
6. Build command: `next build`
7. Output directory: `.next`

---

## Environment Variables (Vercel)

Set in **Project → Settings → Environment Variables**

```
NEXT_PUBLIC_API_BASE_URL=https://<azure-backend>.azurewebsites.net
NEXT_PUBLIC_SUPABASE_URL=https://<project>.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=xxxxxxxx
```

Rules:

* Only public-safe keys prefixed with `NEXT_PUBLIC_`
* NEVER expose service role key

---

# 3️⃣ Backend Deployment – Azure App Service

## Create Azure Resources

1. Create Resource Group
2. Create Azure App Service (Linux)
3. Runtime: Python 3.11
4. Region: Same as Azure OpenAI (reduce latency)
5. Pricing Tier: Basic (B1) sufficient for hackathon

---

## Uvicorn Configuration

Startup Command:

```
gunicorn main:app -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --timeout 120
```

App Service:

* Startup file: leave empty (use command above)
* Port: Azure auto-maps (use 8000 internally)

---

## Backend Environment Variables (Azure App Service → Configuration)

```
AZURE_OPENAI_API_KEY=xxxxxxxx
AZURE_OPENAI_ENDPOINT=https://<resource>.openai.azure.com/
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=embedding-model-name
AZURE_OPENAI_CHAT_DEPLOYMENT=chat-model-name

SUPABASE_URL=https://<project>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=xxxxxxxx

SIMILARITY_THRESHOLD=0.78
HIGH_THRESHOLD=0.90
MID_THRESHOLD=0.84

TOP_K=5
```

Rules:

* No hardcoded secrets in code
* Threshold constants must match backend logic
* TOP_K fixed at 5 (non-negotiable)

---

## Manual Deploy (Hackathon Mode)

Option A – ZIP Deploy:

1. `pip install -r requirements.txt`
2. Zip backend folder
3. Azure → Deployment Center → Zip Deploy
4. Restart app

Option B – GitHub Deploy:

* Connect GitHub repo
* Automatic build on push

Hackathon recommendation: **ZIP deploy (faster & controlled)**

---

# 4️⃣ Supabase Configuration

## Step 1 – Create Project

* Region: Same as Azure backend (latency)
* Save DB password securely

---

## Step 2 – Enable pgvector

Run in SQL Editor:

```sql
create extension if not exists vector;
```

Verify:

```sql
select * from pg_extension where extname='vector';
```

---

## Step 3 – Tables

Ensure tables exist:

* subjects
* documents
* chunks (embedding vector column)

Index:

```sql
create index on chunks using ivfflat (embedding vector_cosine_ops);
create index on chunks(subject_id);
```

---

## Step 4 – Storage

* Create bucket: `notes`
* Public access: OFF
* Files stored with subject_id prefix

---

# 5️⃣ CI/CD Strategy (Hackathon Simple)

## Frontend

GitHub → Vercel auto deploy
Every push to `main` triggers build.

No staging environment required.

---

## Backend

Manual deploy to Azure:

* Freeze backend at Hour 6
* Zip + upload
* Final restart
* No auto CI needed for hackathon

---

# 6️⃣ Local Development Setup

## 1. Clone Repo

```
git clone <repo>
cd project
```

---

## 2. Backend Local Setup

```
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create `.env`:

```
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=
AZURE_OPENAI_CHAT_DEPLOYMENT=
SUPABASE_URL=
SUPABASE_SERVICE_ROLE_KEY=
SIMILARITY_THRESHOLD=0.78
HIGH_THRESHOLD=0.90
MID_THRESHOLD=0.84
TOP_K=5
```

Run:

```
uvicorn main:app --reload --port 8000
```

Backend runs:
[http://localhost:8000](http://localhost:8000)

---

## 3. Frontend Local Setup

```
cd frontend
npm install
```

Create `.env.local`:

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_ANON_KEY=
```

Run:

```
npm run dev
```

Frontend runs:
[http://localhost:3000](http://localhost:3000)

---

# 7️⃣ Environment Variable Master List

## Backend Required

* AZURE_OPENAI_API_KEY
* AZURE_OPENAI_ENDPOINT
* AZURE_OPENAI_EMBEDDING_DEPLOYMENT
* AZURE_OPENAI_CHAT_DEPLOYMENT
* SUPABASE_URL
* SUPABASE_SERVICE_ROLE_KEY
* SIMILARITY_THRESHOLD
* HIGH_THRESHOLD
* MID_THRESHOLD
* TOP_K

## Frontend Required

* NEXT_PUBLIC_API_BASE_URL
* NEXT_PUBLIC_SUPABASE_URL
* NEXT_PUBLIC_SUPABASE_ANON_KEY

---

# 8️⃣ Production Deployment Checklist

## Infrastructure

* [ ] Azure App Service created
* [ ] Azure OpenAI deployments ready
* [ ] Supabase project created
* [ ] pgvector enabled
* [ ] Storage bucket created

---

## Backend

* [ ] Environment variables set
* [ ] Zip deployed
* [ ] App restarted
* [ ] `/chat` endpoint responding
* [ ] Refusal format verified
* [ ] top_k = 5 verified

---

## Frontend

* [ ] Environment variables set
* [ ] API URL correct
* [ ] Subject creation works
* [ ] Upload works
* [ ] Chat works
* [ ] Study Mode works
* [ ] Mobile layout verified

---

## Security

* [ ] No secrets in frontend bundle
* [ ] Service role key only in backend
* [ ] CORS restricted to Vercel domain
* [ ] Debug logs removed

---

# 9️⃣ Final Hackathon Rules

* Single backend instance only
* No background workers
* No queues
* No microservices
* No Kubernetes
* No autoscaling config
* No overengineering
* Freeze infra at Hour 6

---

# ✅ Final State

Frontend: Vercel (auto deploy)
Backend: Azure App Service (manual deploy)
Database: Supabase (pgvector enabled)
LLM: Azure OpenAI

Simple. Stable. Demo-ready.
