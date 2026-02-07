# LearnSphere LMS - Windows Local Setup Guide

## ⚡ Quick Start (Windows 10/11)

This guide sets up Odoo 17 locally on Windows without Docker. **Setup time: 30-45 minutes**

---

## Step 1: Install Python 3.11

```powershell
# Download from:
# https://www.python.org/downloads/release/python-3110/

# Run installer with these options:
# ✅ "Add Python to PATH"
# ✅ "Install pip"
# ✅ Install for all users

# Verify installation:
python --version
pip --version
```

---

## Step 2: Install PostgreSQL 15

```powershell
# Download from:
# https://www.postgresql.org/download/windows/

# Run installer with these settings:
# Port: 5432
# Password: odoo
# Superuser: postgres
# Install pgAdmin: Yes

# After installation, verify:
psql --version
```

---

## Step 3: Create PostgreSQL User for Odoo

```powershell
# Open pgAdmin (search in Windows Start menu)
# Or use command line:

psql -U postgres

# In psql prompt, run:
CREATE USER odoo WITH PASSWORD 'odoo';
ALTER USER odoo CREATEDB;
\q
```

---

## Step 4: Create Project Folders

```powershell
# Create directory structure
New-Item -Path "C:\odoo17" -ItemType Directory -Force
New-Item -Path "C:\odoo17\odoo-bin" -ItemType Directory -Force
New-Item -Path "C:\odoo17\addons" -ItemType Directory -Force

cd C:\odoo17
```

---

## Step 5: Download Odoo 17

```powershell
cd C:\odoo17

# Download or clone Odoo
# Option A: Using Git (if installed)
git clone --depth 1 --branch 17.0 https://github.com/odoo/odoo.git odoo-bin

# Option B: Manual Download
# Visit: https://github.com/odoo/odoo/releases/tag/17.0
# Download ZIP and extract to C:\odoo17\odoo-bin
```

---

## Step 6: Setup Python Virtual Environment

```powershell
cd C:\odoo17

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate again:
.\venv\Scripts\Activate.ps1
```

---

## Step 7: Install Dependencies

```powershell
# You should see (venv) in your prompt

cd C:\odoo17\odoo-bin

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Install additional Windows requirements
pip install pywin32
python -m pip install --upgrade setuptools

# If installation fails on any package, try:
pip install --no-cache-dir -r requirements.txt
```

**Common issues during pip install:**
- If compilation fails: Install Visual C++ Build Tools
- If psycopg2 fails: Install Windows PostgreSQL client

---

## Step 8: Copy LearnSphere Module

```powershell
# Copy the learnsphere_core module to addons folder
Copy-Item "D:\Elearning\learnsphere_core" "C:\odoo17\addons\" -Recurse -Force

# Verify copy:
Get-ChildItem C:\odoo17\addons\learnsphere_core
```

---

## Step 9: Create Odoo Configuration File

Create file: **C:\odoo17\odoo.conf**

```ini
[options]
addons_path = C:\odoo17\addons,C:\odoo17\odoo-bin\addons
admin_passwd = admin123
db_host = 127.0.0.1
db_port = 5432
db_user = odoo
db_password = odoo
database = learnsphere
http_port = 8069
workers = 0
```

---

## Step 10: Start Odoo Server

```powershell
# Make sure virtual environment is activated
# You should see (venv) in prompt

cd C:\odoo17\odoo-bin

# Start Odoo
python odoo-bin.py -c ..\odoo.conf

# You should see output like:
# 2026-02-07 12:00:00,000 60000 INFO odoo.service.server: Listening on 127.0.0.1:8069
# 2026-02-07 12:00:00,000 60000 INFO odoo.service.server: Started HTTP service on 127.0.0.1:8069
```

---

## Step 11: Initialize Database

**Open in New PowerShell Window:**

```powershell
# Create Odoo database
cd C:\odoo17\odoo-bin
.\venv\Scripts\Activate.ps1

python odoo-bin.py -c ..\odoo.conf -d learnsphere --init=base,web,website,portal,learnsphere_core --stop-after-init

# This will:
# 1. Create "learnsphere" database
# 2. Install base modules
# 3. Install learnsphere_core module
# 4. Exit after initialization

# Expected time: 5-10 minutes
```

---

## Step 12: Access Odoo Web Interface

```
Open in your browser:
http://localhost:8069

Login:
- Email: admin@example.com
- Password: admin
```

---

## Step 13: Create Sample Course Data

### Via Web Interface:

1. **Login** with admin credentials
2. **Go to:** eLearning → Courses
3. **Create Course:**
   - Title: "Python 101"
   - Category: Create new "Programming"
   - Price: 0 (Free)
   - Visibility: Public
   - SAVE
4. **Add Lesson:**
   - Go to Lessons tab
   - Click "Add"
   - Title: "Introduction to Python"
   - Type: Document
   - Content: Add sample content
   - SAVE
5. **Publish Course**
6. **Create Quiz (Optional):**
   - Go to Quizzes tab
   - Create quiz with questions

### Via SQL (Database):

```sql
-- Create test user
INSERT INTO res_users (name, login, password, create_date, write_date)
VALUES ('Learner User', 'learner@example.com', 'learner123', NOW(), NOW());

-- Create test course
INSERT INTO learnsphere_course (name, description, state, visibility, create_date, write_date)
VALUES ('Python Basics', 'Learn Python basics', 'published', 'public', NOW(), NOW());
```

---

## Step 14: Test Website Frontend

```
Open in browser:
http://localhost:8069/courses

You should see:
✅ Course catalog page
✅ Course listings
✅ Search/Filter functionality
✅ Course detail pages
✅ Enrollment functionality
✅ Dashboard (after login)
```

---

## Testing Checklist

- [ ] Can access http://localhost:8069
- [ ] Can login with admin credentials
- [ ] Backend modules accessible (Courses, Lessons, Quizzes)
- [ ] Can create a sample course
- [ ] Can access /courses on website
- [ ] Can view course detail page
- [ ] Can logout and login as different user
- [ ] Can enroll in course as learner
- [ ] Can view lesson player
- [ ] Can save quiz answers
- [ ] Can submit quiz and see results
- [ ] Points/badges are calculated
- [ ] Dashboard shows enrolled courses
- [ ] Profile page shows achievements

---

## Useful Commands

```powershell
# Activate virtual environment (every time):
cd C:\odoo17
.\venv\Scripts\Activate.ps1

# Start server:
cd C:\odoo17\odoo-bin
python odoo-bin.py -c ..\odoo.conf

# Stop server:
# Press Ctrl+C in PowerShell

# Access database:
cd C:\odoo17
psql -U odoo -d learnsphere

# View Odoo logs:
# Check console output in PowerShell

# Restart Odoo (when developing):
# Stop (Ctrl+C) and start again

# Update module after code changes:
# In Odoo web interface:
# 1. Go to Apps
# 2. Search for "LearnSphere"
# 3. Click menu (•••) → Upgrade
# OR restart Odoo server with -c option
```

---

## Troubleshooting

### ❌ Python not found
```
Solution:
1. Reinstall Python
2. Check "Add Python to PATH"
3. Restart PowerShell after installation
```

### ❌ PostgreSQL connection error
```
Solution:
1. Verify PostgreSQL is running:
   Get-Service PostgreSQL-x64-* | Start-Service

2. Check user exists:
   psql -U postgres
   \du

3. Reset password:
   ALTER USER odoo WITH PASSWORD 'odoo';
```

### ❌ Port 8069 already in use
```
Solution:
# Find process using port:
netstat -ano | findstr :8069

# Kill process:
taskkill /PID <PID> /F

# Or use different port in odoo.conf:
http_port = 8070
```

### ❌ Module not loading
```
Solution:
1. Clear cache:
   - Remove C:\odoo17\addons\.cache

2. Restart Odoo:
   python odoo-bin.py -c ..\odoo.conf --dev=all

3. In web: Apps → Update List → Search LearnSphere
```

### ❌ Import errors
```
Solution:
pip install --upgrade setuptools wheel
pip install --no-cache-dir -r requirements.txt
```

---

## Development Mode

For active development:

```powershell
cd C:\odoo17\odoo-bin

# Run in development mode with auto-reload:
python odoo-bin.py -c ..\odoo.conf --dev=all

# This enables:
✅ Auto-restart on code changes
✅ Detailed error messages
✅ Disable minification of CSS/JS
✅ Enable Python debugger
```

---

## Performance Tips

```ini
# In odoo.conf for production-like setup:

db_maxconn = 64
workers = 4
longpolling_port = 8072
server_wide_modules = base,web

# Then restart Odoo
```

---

## Next Steps

1. **Create more courses** with different lesson types
2. **Test quiz system** with multiple questions
3. **Enroll multiple users** and test interactions
4. **Check reporting** in eLearning dashboard
5. **Verify badge assignment** when courses complete
6. **Test mobile responsiveness** of website
7. **Export data** for backup (if needed)

---

## Backup & Maintenance

```powershell
# Backup database:
pg_dump -U odoo -d learnsphere > learnsphere_backup.sql

# Restore database:
psql -U odoo -d learnsphere < learnsphere_backup.sql

# Backup Odoo data:
Copy-Item "C:\odoo17\addons\learnsphere_core" "C:\odoo17\backup\learnsphere_core_backup" -Recurse
```

---

## Production Deployment

When ready for production, consider:
- Nginx reverse proxy
- SSL certificate
- Separate database server
- Systemd service (on Linux)
- Supervisor for process management
- Multiple workers for scaling
- Redis for caching

For now, use local setup for testing and development.

---

## Support Resources

- **Odoo Documentation:** https://www.odoo.com/documentation/17.0/
- **LearnSphere Module Docs:** See `FEATURE_SHOWCASE.md`
- **PostgreSQL Help:** https://www.postgresql.org/docs/
- **Python Issues:** https://docs.python.org/3/

---

**You're all set!** Follow the steps above and you'll have LearnSphere running locally.

If any issues, check the Troubleshooting section or review Odoo logs in the PowerShell window.

Happy learning! 🎓
