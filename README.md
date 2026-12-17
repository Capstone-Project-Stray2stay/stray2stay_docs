# Stray2Stay — Installation Guide

Stray2Stay is a web platform for rehoming stray cats and dogs, with AI breed detection.
CSC498/CSC499 Capstone, [SW] Group 13, Faculty of Information Technology, KMUTT.

The system has three services:

| Service | Repository | Tech | Runs on |
| --- | --- | --- | --- |
| AI service (breed detection) | [stray2stay_ai_backend](https://github.com/Capstone-Project-Stray2stay/stray2stay_ai_backend) | Python, FastAPI, PyTorch (ViT) | http://localhost:8000 |
| Backend API | [stray2stay_backend](https://github.com/Capstone-Project-Stray2stay/stray2stay_backend) | Go, Fiber, MySQL, MongoDB | http://localhost:3000 |
| Frontend | [stray2stay_frontend](https://github.com/Capstone-Project-Stray2stay/stray2stay_frontend) | React, TypeScript, Vite, Bun | http://localhost:5173 |

---

## 1. Prerequisites

Install these first:

| Tool | Version | Check with |
| --- | --- | --- |
| [Git](https://git-scm.com/downloads) | any | `git --version` |
| [Python](https://www.python.org/downloads/) | 3.12 | `python --version` |
| [Go](https://go.dev/dl/) | 1.25 or newer | `go version` |
| [Bun](https://bun.sh/) | 1.x | `bun --version` |
| [MySQL](https://dev.mysql.com/downloads/) | 8.x | `mysql --version` |
| [MongoDB Community](https://www.mongodb.com/try/download/community) | 7.x or newer | `mongod --version` |

You also need accounts/keys for:
- **Cloudinary** (image uploads): Cloud name, API key, API secret
- **Google OAuth** (Sign in with Google): Client ID and Client Secret, with
  `http://localhost:3000/api/user/oauth/google/callback` added as an authorized redirect URI
- **Gemini API key** (optional): AI adoption summaries are skipped without it

## 2. Clone the repositories

```bash
mkdir stray2stay && cd stray2stay
git clone https://github.com/Capstone-Project-Stray2stay/stray2stay_docs.git
git clone https://github.com/Capstone-Project-Stray2stay/stray2stay_ai_backend.git
git clone https://github.com/Capstone-Project-Stray2stay/stray2stay_backend.git
git clone https://github.com/Capstone-Project-Stray2stay/stray2stay_frontend.git
```

## 3. Download the AI models

The trained models (~1 GB) are too large for GitHub. Use Python **3.12** for the AI service (requirements.txt pins PyTorch 2.5.1, tested on 3.12).

1. Download **models.zip** from Google Drive: **[models.zip](https://drive.google.com/file/d/17sie4N02T5oR4ERdrwgPTjjE7GkyOHLa/view?usp=sharing)**
2. Extract it into `stray2stay_ai_backend/app/`. On Windows (PowerShell, from the `stray2stay` folder):

```powershell
Expand-Archive "$env:USERPROFILE\Downloads\models.zip" -DestinationPath stray2stay_ai_backend\app\ -Force
```

The folders must look like this:

```
stray2stay_ai_backend/app/models/
├── cat_model/                      (config.json, model.safetensors, preprocessor_config.json)
├── cat_british_american_scottish/  (config.json, model.safetensors, preprocessor_config.json)
└── dog_model/                      (config.json, model.safetensors, preprocessor_config.json)
```

## 4. Set up the databases

**MySQL** — create the database and tables:

```bash
mysql -u root -p -e "CREATE DATABASE stray2stay CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -u root -p stray2stay < stray2stay_docs/database/schema.sql
```

> Windows PowerShell does not support `<`. Run the second command in **Command Prompt (cmd)**,
> or in MySQL Workbench open `stray2stay_docs/database/schema.sql` and execute it on the `stray2stay` schema.

**MongoDB** — make sure the MongoDB server is running on `mongodb://127.0.0.1:27017`, then load the
breed reference data (the app's Breed and Color lists come from the `catBreeds` / `dogBreeds` collections):

```bash
cd stray2stay_docs/database
py -3.12 -m pip install pymongo      # macOS/Linux: python3.12 -m pip install pymongo
py -3.12 seed_mongo.py               # macOS/Linux: python3.12 seed_mongo.py
cd ../..
```

You should see `catBreeds: 19 documents in stray2stay` and `dogBreeds: 45 documents in stray2stay`.

> `catBreeds.json` / `dogBreeds.json` hold the breeds the AI models recognise, with common colours.
> Maintainers with access to the team database can refresh them with `export_breeds.py`.

## 5. Create the `.env` files

Copy each template, then fill in your own values (passwords, keys):

```bash
cp stray2stay_docs/env/ai_backend.env.example stray2stay_ai_backend/.env
cp stray2stay_docs/env/backend.env.example    stray2stay_backend/.env
cp stray2stay_docs/env/frontend.env.example   stray2stay_frontend/.env
```

On Windows Command Prompt use `copy` instead of `cp` and `\` instead of `/`.

In `stray2stay_backend/.env`, set at least: `MYSQL_DB_PASSWORD`, `SESSION_SECRET`, `JWT_SECRET`,
`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and the three `CLOUDINARY_*` values.
The backend will not start if a required value is missing.

## 6. Start the AI service (terminal 1)

Windows (PowerShell):

```powershell
cd stray2stay_ai_backend
Set-ExecutionPolicy -Scope Process Bypass -Force   # lets PowerShell run the venv activate script
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --app-dir app --host 0.0.0.0 --port 8000
```

macOS/Linux:

```bash
cd stray2stay_ai_backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --app-dir app --host 0.0.0.0 --port 8000
```

Check: open http://localhost:8000/api/test — you should see `{"message":"Hello FastAPI"}`.
Interactive API docs: http://localhost:8000/docs

## 7. Start the backend (terminal 2)

```bash
cd stray2stay_backend
go mod tidy
go run ./cmd
```

Check: the terminal shows the server listening on port 3000 with no
`missing required environment variables` error.

## 8. Start the frontend (terminal 3)

```bash
cd stray2stay_frontend
bun install
bun run dev
```

Open **http://localhost:5173** in your browser.

## 9. Verify the system works

1. **Sign up** with email and password, log in, accept the Personal Data Protection Notice and fill in your user information.
2. **Rehome a pet**: choose *Cat* or *Dog*, upload a photo and press **Next** — the **Breed is filled in automatically by the AI service**.
   Fill in the remaining details, press **Next**, then **Finish**. The pet appears on the **Adopt** page.
3. **Adopt**: log out, sign up a second account, open the pet from the **Adopt** page, press **Adopt this pet**,
   answer the screening form and **Submit** — the button changes to **Pending Approval**.
4. **Notifications**: log back in as the first account and open the bell icon — there is a **New adoption request**.

## 10. Run the tests (optional)

```bash
cd stray2stay_frontend && bun run test        # frontend unit tests (Vitest)
cd stray2stay_backend  && go test ./...       # backend unit + integration tests
```

---

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `missing required environment variables: [...]` | Add the listed keys to `stray2stay_backend/.env` |
| AI service: `No such file or directory ... models/...` | Models are not extracted to `stray2stay_ai_backend/app/models/` (step 3) |
| Backend: `missing go.sum entry` | Run `go mod tidy` in `stray2stay_backend` |
| Browser shows CORS errors | `ORIGIN` in backend `.env` must be `http://localhost:5173`; `BACKEND_ORIGINS` in AI `.env` must be `http://localhost:3000` |
| Google sign-in: `redirect_uri_mismatch` | Add `http://localhost:3000/api/user/oauth/google/callback` to the OAuth client in Google Cloud Console |
| Breed / Color dropdowns are empty | Load the breed data into MongoDB (step 4, `seed_mongo.py`) |
| Breed detection is slow the first time | Normal — the models load on CPU when the AI service starts |
