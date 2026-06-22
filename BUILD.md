# TradeLearn — Build & Deploy Guide

## Running locally (development)
```bash
cd tradelearn2
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 seed.py
python3 app.py          # → open http://127.0.0.1:5000
```

---

## Running as a desktop app (no Terminal window)
```bash
pip install pywebview
python3 launch.py
```
This opens a native Mac window. No Terminal needed — just double-click launch.py
or build the proper .app below.

---

## Building a proper Mac .app (double-click to open)

### Step 1 — Install PyInstaller
```bash
pip install pyinstaller
```

### Step 2 — Build the app
```bash
pyinstaller launch.spec
```
This creates `dist/TradeLearn.app`

### Step 3 — Move to Applications
```bash
cp -r dist/TradeLearn.app /Applications/
```
Now TradeLearn appears in your Applications folder and Launchpad.
Double-click to open — no Terminal needed ever again.

---

## Deploying online (PythonAnywhere — free, permanent)

### Why PythonAnywhere?
- Free forever (not just 30/90 days like Render)
- Includes free MySQL database that never resets
- Designed specifically for Python/Flask apps
- Your URL: yourusername.pythonanywhere.com

### Step 1 — Sign up
Go to pythonanywhere.com → create a free account

### Step 2 — Upload your code
In PythonAnywhere dashboard → Files tab → Upload your tradelearn2 folder

### Step 3 — Install packages
In PythonAnywhere → Consoles → Bash:
```bash
pip3 install --user flask bcrypt pyjwt yfinance pymysql
```

### Step 4 — Set up MySQL database
PythonAnywhere dashboard → Databases tab:
- Create a new MySQL database (e.g. yourusername$tradelearn)
- Note the hostname, username, password, database name

### Step 5 — Set the DATABASE_URL environment variable
In PythonAnywhere → Web tab → Environment variables:
```
DATABASE_URL = mysql://yourusername:password@yourusername.mysql.pythonanywhere-services.com/yourusername$tradelearn
```

### Step 6 — Configure the web app
PythonAnywhere → Web tab:
- Source code: /home/yourusername/tradelearn2
- Working directory: /home/yourusername/tradelearn2
- WSGI file: edit it to contain:
```python
import sys
sys.path.insert(0, '/home/yourusername/tradelearn2')
from app import app as application
```

### Step 7 — Reload
Click the green Reload button. Your app is live at:
https://yourusername.pythonanywhere.com

---

## Both at once (desktop + online database)
Set the DATABASE_URL on your Mac too:
```bash
export DATABASE_URL="mysql://user:pass@host/dbname"
python3 launch.py
```
Now your desktop app and the web app share the same database.
