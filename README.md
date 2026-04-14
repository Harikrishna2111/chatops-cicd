# 🤖 ChatOps CI/CD Automation with Discord + GitHub Actions + Docker

A complete DevOps project that lets your team trigger build and deployment pipelines
directly from **Discord** using simple chat commands — powered by **GitHub Actions**
and **Docker**.

```
You type in Discord:          Bot triggers pipeline:         Bot reports back:
!deploy main staging   →   GitHub Actions runs   →   ✅ Deployed to staging!
```

---

## 📐 Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         YOUR LOCAL MACHINE                          │
│                                                                     │
│   ┌──────────────┐    Docker Compose    ┌──────────────────────┐   │
│   │  Discord Bot │ ──────────────────▶  │   Flask App          │   │
│   │  (bot.py)    │                      │   (app.py)           │   │
│   └──────┬───────┘                      │   Port 5000          │   │
│          │                              └──────────────────────┘   │
└──────────┼──────────────────────────────────────────────────────────┘
           │
           │ GitHub API (workflow_dispatch)
           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          GITHUB ACTIONS                             │
│                                                                     │
│   build.yml:   Checkout → Install → Pytest → Notify Discord        │
│   deploy.yml:  Checkout → Docker Build → Push GHCR → Run Container │
└─────────────────────────────────────────────────────────────────────┘
           │
           │ Discord Webhook (build results)
           ▼
┌─────────────────────┐
│   DISCORD SERVER    │   ← Results posted automatically here
└─────────────────────┘
```

---

## 📁 Project Structure

```
chatops-cicd/
├── app/                        # Python Flask application
│   ├── app.py                  # Flask routes (/health, /api/info, /)
│   ├── requirements.txt        # Flask, gunicorn, pytest
│   ├── Dockerfile              # Multi-stage production build
│   └── tests/
│       └── test_app.py         # Pytest unit tests
│
├── bot/                        # Discord ChatOps bot
│   ├── bot.py                  # All 5 commands: !build !deploy !status !rollback !help
│   ├── requirements.txt        # discord.py, requests, python-dotenv
│   └── Dockerfile
│
├── .github/
│   └── workflows/
│       ├── build.yml           # Build & Test pipeline
│       └── deploy.yml          # Docker build → GHCR push → Deploy
│
├── docker-compose.yml          # Run app + bot with one command
├── .env.example                # Template for secrets
├── .gitignore
└── README.md                   # This file
```

---

## ✅ Prerequisites

Install the following tools on your **Windows** machine.

### 1. Install Git
1. Go to https://git-scm.com/download/win
2. Download and run the installer (use all default options)
3. Verify: Open **Command Prompt** and run:
   ```
   git --version
   ```
   Expected output: `git version 2.x.x`

---

### 2. Install Docker Desktop
Docker runs your app and bot as containers.

1. Go to https://www.docker.com/products/docker-desktop/
2. Download **Docker Desktop for Windows**
3. Run the installer (enable WSL 2 if prompted)
4. Restart your computer after installation
5. Open Docker Desktop and wait for the green "Engine running" status
6. Verify in Command Prompt:
   ```
   docker --version
   docker compose version
   ```

---

### 3. Install Python (optional — only needed for local testing)
1. Go to https://www.python.org/downloads/
2. Download Python **3.11** or newer
3. During install, check **"Add Python to PATH"**
4. Verify:
   ```
   python --version
   ```

---

## 🚀 Step-by-Step Setup Guide

### PHASE 1 — Create GitHub Repository

**Step 1.1 — Create a new repo on GitHub**
1. Go to https://github.com and log in
2. Click the **"+"** icon → **New repository**
3. Repository name: `chatops-cicd`
4. Set to **Public**
5. Do NOT initialize with README (we'll push our own files)
6. Click **Create repository**

**Step 1.2 — Clone this project and push to your repo**

Open Command Prompt in the folder where you downloaded/unzipped this project:

```cmd
cd chatops-cicd
git init
git add .
git commit -m "Initial commit: ChatOps CI/CD project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/chatops-cicd.git
git push -u origin main
```

> Replace `YOUR_USERNAME` with your actual GitHub username.

---

### PHASE 2 — Get GitHub Personal Access Token

The Discord bot uses this token to trigger GitHub Actions workflows via the API.

**Step 2.1 — Create the token**
1. Go to https://github.com/settings/tokens
2. Click **"Generate new token (classic)"**
3. Give it a name: `chatops-bot-token`
4. Set expiration: **90 days** (or No expiration for learning)
5. Check these scopes:
   - ✅ `repo` (full repo access)
   - ✅ `workflow` (trigger GitHub Actions)
   - ✅ `write:packages` (push to GHCR)
6. Click **Generate token**
7. **COPY THE TOKEN NOW** — you cannot see it again!

---

### PHASE 3 — Create the Discord Bot

**Step 3.1 — Create a Discord Application**
1. Go to https://discord.com/developers/applications
2. Click **"New Application"**
3. Name it: `ChatOps Bot`
4. Click **Create**

**Step 3.2 — Create the Bot**
1. In the left sidebar, click **"Bot"**
2. Click **"Add Bot"** → **"Yes, do it!"**
3. Under **Token**, click **"Reset Token"** → **Copy the token**
   > Save this — it's your `DISCORD_BOT_TOKEN`
4. Scroll down to **Privileged Gateway Intents**
5. Enable **"Message Content Intent"** ← Very important!
6. Click **Save Changes**

**Step 3.3 — Set Bot Permissions**
1. In the left sidebar, click **"OAuth2"** → **"URL Generator"**
2. Under **Scopes**, check: `bot`
3. Under **Bot Permissions**, check:
   - ✅ Send Messages
   - ✅ Read Messages/View Channels
   - ✅ Embed Links
   - ✅ Read Message History
4. Copy the generated URL at the bottom

**Step 3.4 — Invite Bot to Your Server**
1. Create a Discord server (or use an existing one):
   - Open Discord → Click **"+"** on the left → **Create My Own** → **For me and my friends**
2. Open the URL you copied in Step 3.3
3. Select your server from the dropdown → Click **Authorize**
4. Complete the CAPTCHA

---

### PHASE 4 — Create Discord Webhook (for pipeline notifications)

**Step 4.1 — Create a webhook in your server**
1. Open your Discord server
2. Right-click the channel you want notifications in → **Edit Channel**
3. Click **"Integrations"** → **"Webhooks"** → **"New Webhook"**
4. Name it: `GitHub Actions`
5. Click **"Copy Webhook URL"**
   > Save this — it's your `DISCORD_WEBHOOK_URL`

**Step 4.2 — Add the webhook URL to GitHub Secrets**
1. Go to your GitHub repo → **Settings** → **Secrets and variables** → **Actions**
2. Click **"New repository secret"**
3. Name: `DISCORD_WEBHOOK_URL`
4. Value: (paste the webhook URL)
5. Click **Add secret**

---

### PHASE 5 — Configure Environment Variables

**Step 5.1 — Create your .env file**

In the project folder, copy the example file:

```cmd
copy .env.example .env
```

**Step 5.2 — Open .env in Notepad and fill in your values:**

```cmd
notepad .env
```

Fill in each value:

```env
DISCORD_BOT_TOKEN=MTIz...        ← From Phase 3, Step 3.2
GITHUB_TOKEN=ghp_abc...          ← From Phase 2, Step 2.1
GITHUB_OWNER=your_username       ← Your GitHub username
GITHUB_REPO=chatops-cicd         ← The repo name you created
APP_ENV=development
APP_VERSION=1.0.0
```

Save and close Notepad.

---

### PHASE 6 — Run the Project

**Step 6.1 — Build and start everything**

Open Command Prompt in the project folder:

```cmd
docker compose up --build
```

This will:
- Build the Flask app Docker image
- Build the Discord bot Docker image
- Start both containers

Wait for these messages:
```
chatops-app  | [INFO] Listening at: http://0.0.0.0:5000
chatops-bot  | ✅ ChatOps Bot is online as ChatOps Bot#1234
```

**Step 6.2 — Verify the app is running**

Open a new Command Prompt window and test:

```cmd
curl http://localhost:5000/health
```

Expected response:
```json
{"service": "chatops-demo-app", "status": "healthy"}
```

---

### PHASE 7 — Test the Discord Bot

Open your Discord server and type these commands in your channel:

**Test 1 — View all commands:**
```
!help
```
You should see a blue embed with all 5 commands listed.

**Test 2 — Trigger a build:**
```
!build main
```
You should see:
- Bot replies: "🔄 Triggering build pipeline..."
- Bot sends green embed: "✅ Build Pipeline Triggered"
- GitHub Actions workflow starts (visible at: `https://github.com/YOUR_USERNAME/chatops-cicd/actions`)
- After ~1-2 minutes, Discord gets a notification: "✅ Build Passed"

**Test 3 — Check pipeline status:**
```
!status
```
You should see the latest run's status, branch, and commit hash.

**Test 4 — Deploy to staging:**
```
!deploy main staging
```
This triggers the deploy workflow which builds a Docker image, pushes it to GHCR, and runs it.

**Test 5 — Rollback:**
```
!rollback
```
Triggers the rollback variant of the deploy workflow.

---

## 🔍 Understanding the Code

### How `!build` works (step by step)

```
1. You type:  !build main
              ↓
2. bot.py receives the command, calls:
   POST https://api.github.com/repos/YOU/chatops-cicd/actions/workflows/build.yml/dispatches
   Body: { "ref": "main", "inputs": { "branch": "main" } }
              ↓
3. GitHub Actions picks up the workflow_dispatch event and runs build.yml:
   - Checks out your code
   - Installs Python dependencies
   - Runs pytest tests
              ↓
4. At the end of build.yml, a curl command sends a message to your Discord webhook:
   POST https://discord.com/api/webhooks/YOUR_WEBHOOK
   Body: { "embeds": [{ "title": "✅ Build Passed", ... }] }
              ↓
5. Discord displays the notification in your channel
```

### How the bot authenticates with GitHub

The bot uses your **GitHub Personal Access Token** in the Authorization header:
```
Authorization: Bearer ghp_your_token_here
```

This tells GitHub "yes, this request is from someone with permission to trigger workflows."

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| Bot doesn't come online | Check `DISCORD_BOT_TOKEN` in `.env` is correct |
| `!build` returns ❌ Failed | Check `GITHUB_TOKEN` has `workflow` scope, and `GITHUB_OWNER`/`GITHUB_REPO` are correct |
| No Discord notification after build | Check `DISCORD_WEBHOOK_URL` secret in GitHub repo settings |
| Docker build fails | Make sure Docker Desktop is running and you have internet |
| Port 5000 already in use | Run `docker compose down` then `docker compose up` again |
| `Message Content Intent` error | Go to Discord Developer Portal → Bot → Enable "Message Content Intent" |

---

## 🛑 Stopping the Project

```cmd
docker compose down
```

---

## 📚 What You Learned

By completing this project you now understand:

- **ChatOps** — running DevOps operations through a chat interface
- **Discord bot development** — using discord.py, commands, and embeds
- **GitHub Actions** — writing YAML workflows with `workflow_dispatch` triggers
- **Docker** — building and running containerized applications
- **GitHub Container Registry** — pushing and pulling Docker images via GHCR
- **Webhooks** — sending automated messages from GitHub to Discord
- **Environment secrets** — keeping credentials safe with `.env` and GitHub Secrets
- **API integration** — calling the GitHub REST API from Python

---

## 🔮 What to Add Next

Once comfortable, extend the project with:

- **Role-based access** — only allow `@DevOps` role to use `!deploy production`
- **Approval workflow** — bot asks for confirmation before deploying to production
- **Kubernetes deployment** — replace Docker run with `kubectl apply`
- **Prometheus + Grafana** — add metrics and dashboards
- **Slash commands** — upgrade from prefix commands (`!`) to Discord slash commands (`/`)
