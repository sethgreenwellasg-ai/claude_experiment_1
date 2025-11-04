# Python Development Environment Setup

## Current Project Setup

This project is configured with:
- **Python 3.13.9**
- **Virtual environment** (venv) in `./venv/`
- **Packages installed**: Flask, requests
- **Claude settings** enabled for autonomous development

### Activating the Virtual Environment

**Using VSCode (Recommended):**
VSCode will automatically activate the venv when you open the integrated terminal. This is configured in `.vscode/settings.json`.

Just open the project in VSCode and the terminal will show `(venv)` automatically!

**Using regular Terminal:**
If you're using a standalone terminal, activate manually:

```bash
source venv/bin/activate
```

To deactivate:
```bash
deactivate
```

### Installing Additional Packages

With venv activated:
```bash
pip install package_name
```

### Running Python Scripts

```bash
python script_name.py
```

### Using Pickle Files

Pickle is built into Python - no installation needed:

```python
import pickle

# Save data
with open('data.pkl', 'wb') as f:
    pickle.dump(my_data, f)

# Load data
with open('data.pkl', 'rb') as f:
    my_data = pickle.load(f)
```

## API Keys

Your API credentials are stored in `api_keys.txt`:
- **Grok API**
- **Alpha Vantage API** (150 calls/min limit)

## Starting a New Project

1. Create a new folder in `~/Documents/Code/`
2. Copy `.claude_settings.json` from this project
3. Copy `.vscode/` folder from this project (for auto-activation in VSCode)
4. Create virtual environment:
   ```bash
   python3.13 -m venv venv
   ```
5. Install packages (venv will auto-activate in VSCode):
   ```bash
   pip install flask requests
   ```
6. Create `.gitignore` (copy from this project)
7. Open project in VSCode - venv activates automatically!
8. Start coding!

## Creating a GitHub Repository for Your Project

For each new project, you'll want to create a new GitHub repository:

### Option 1: Using GitHub CLI (Recommended)

```bash
# Initialize git in your project folder
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit"

# Create GitHub repo and push (will prompt for public/private)
gh repo create your-repo-name --source=. --push
```

### Option 2: Manual Setup

1. Go to https://github.com/new
2. Create a new repository (choose public or private)
3. In your project folder:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin git@github.com:sethgreenwellasg-ai/your-repo-name.git
   git push -u origin main
   ```

### Useful Git Commands

```bash
# Check status
git status

# Add changes
git add .

# Commit changes
git commit -m "your message"

# Push to GitHub
git push

# Pull latest changes
git pull
```

## Flask Quick Start

Create `app.py`:

```python
from flask import Flask, jsonify
import requests

app = Flask(__name__)

@app.route('/')
def home():
    return "Hello, World!"

@app.route('/api/test')
def test():
    return jsonify({"status": "success", "message": "API working"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

Run with:
```bash
python app.py
```

Visit: http://localhost:5000

## Claude Settings

Both global (`~/Documents/Code/.claude_settings.json`) and project-specific settings are configured to allow Claude to work autonomously with full tool access.
