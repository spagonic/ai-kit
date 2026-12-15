# Installation Guide — HARNKIT *(formerly AI-KIT)*

> **Language:** English | [Italiano](INSTALL.it.md)

Operational guide to install **HARNKIT** (`ai-kit` + `caveman` + `team-memory-mcp`) from `dist/ai-kit.zip` or this Git repository on **Windows, macOS, or Linux**.

---

## Step 1 — Check Prerequisites

- **Python 3.10+** in `PATH` (zero external dependencies: Python stdlib-only).
- **Git** in `PATH` (required for `team-memory-mcp` and recommended for LTM).
- **Automatic Pre-Check** (from the cloned/extracted folder, before installing):
  ```bash
  python3 ./ai-kit/scripts/prereq_check.py   # Windows: python .\ai-kit\scripts\prereq_check.py
  ```
  Reports what is present or missing and prints exact OS commands (`winget` / `brew` / `apt`) for any missing tool.

---

## Step 2 — Download HARNKIT

### Option 0 — 1-Line Installer (fastest)
- **Linux / macOS**: `curl -fsSL https://raw.githubusercontent.com/spagonic/harnkit/main/install.sh | sh`
- **Windows (PowerShell)**: `irm https://raw.githubusercontent.com/spagonic/harnkit/main/install.ps1 | iex`

### Option 1 — From Git (recommended)
```bash
git clone https://github.com/spagonic/harnkit.git
cd harnkit
```

### Option 2 — From Release ZIP (`ai-kit.zip`)
Download `harnkit.zip` from [GitHub Releases](https://github.com/spagonic/harnkit/releases) and extract it:
- **Windows (PowerShell)**:
  ```powershell
  Expand-Archive -Path ".\ai-kit.zip" -DestinationPath "C:\temp\ai-kit-dist" -Force
  cd C:\temp\ai-kit-dist
  ```
- **Linux / macOS**:
  ```bash
  unzip -o ./ai-kit.zip -d ~/ai-kit-dist
  cd ~/ai-kit-dist
  ```

---

## Step 3 — Install Skills Globally (`~/.agents/skills/`)

- **Windows (PowerShell)**:
  ```powershell
  New-Item -ItemType Directory -Force "$env:USERPROFILE\.agents\skills" | Out-Null
  Copy-Item -Recurse -Force ".\ai-kit" "$env:USERPROFILE\.agents\skills\ai-kit"
  Copy-Item -Recurse -Force ".\caveman" "$env:USERPROFILE\.agents\skills\caveman"
  Copy-Item -Recurse -Force ".\team-memory-mcp" "$env:USERPROFILE\.agents\skills\team-memory-mcp"
  ```
- **Linux / macOS**:
  ```bash
  mkdir -p "$HOME/.agents/skills"
  cp -r ./ai-kit ./caveman ./team-memory-mcp "$HOME/.agents/skills/"
  ```

### Install Global `harnkit` Terminal Command & Verify *(also installs `ai-kit` compatibility alias)*

- **Windows (PowerShell)**:
  ```powershell
  python "$env:USERPROFILE\.agents\skills\harnkit\scripts\ai_kit.py" install-cli
  harnkit doctor
  ```
- **Linux / macOS**:
  ```bash
  python3 "$HOME/.agents/skills/harnkit/scripts/ai_kit.py" install-cli
  harnkit doctor
  ```

---

## Step 4 — Initialize a Project

```bash
# Interactive wizard:
harnkit setup /path/to/project

# Non-interactive enterprise profile:
harnkit setup /path/to/project --yes --profile enterprise
```

During the interactive wizard you can configure:
- Target harnesses (`antigravity`, `claude`, `copilot`, `codex`, `cursor`)
- `docs/` enterprise templates & `ltm/` local memory
- Caveman Mode (`lite` / `full` / `ultra`)
- `team-memory-mcp` (shared Git repo/branch + optional `--team-gh-user` multi-account auth)
- Pre-edit backup location (`global` in `~/.ai-kit-backups/` or `local` in `.ai-kit-backup/`)

---

## Step 5 — Updates (Global & Workspaces)

```bash
# Check global vs workspace versions (read-only):
harnkit version --scan-dir ~/projects   # Windows: C:\temp

# Update global skills + all workspaces:
harnkit update --scan-dir ~/projects
```
