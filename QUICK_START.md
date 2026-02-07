# LearnSphere LMS - Quick Start Reference

## 🚀 Installation Choice

**Choose ONE option based on your setup:**

### ✅ Option 1: Local Windows Setup (RECOMMENDED)
- No Docker needed
- Full control over installation
- Easy debugging
- Best for development

**Steps:**
1. Read: `LOCAL_SETUP_WINDOWS.md`
2. Run: `system-check.bat` (checks prerequisites)
3. Run: `init-database.bat` (first time only)
4. Run: `start-server.bat` (to start server)
5. Open: `http://localhost:8069`

---

### 🐳 Option 2: Docker Setup
- Single command setup
- Containerized environment
- Easier deployment later

**Steps:**
1. Ensure Docker Desktop is running
2. Run: `docker compose up -d`
3. Wait 30 seconds
4. Open: `http://localhost:8069`

**Note:** Docker currently has connectivity issues. Use Option 1 instead.

---

## ⚡ Quick Commands

### After Installation Complete:

```powershell
# Start Server
D:\Elearning\start-server.bat

# Initialize Database (First Time Only)
D:\Elearning\init-database.bat

# Check System Status
D:\Elearning\system-check.bat
```

---

## 🌐 Web URLs

Once server is running:

| Page | URL |
|------|-----|
| Odoo Admin | http://localhost:8069 |
| Course Catalog | http://localhost:8069/courses |
| My Courses | http://localhost:8069/my/courses |
| User Profile | http://localhost:8069/my/profile |

---

## 👤 Default Credentials

**Admin User:**
- Email: `admin@example.com`
- Password: `admin`

**Database:**
- Host: `127.0.0.1`
- Port: `5432`
- User: `odoo`
- Password: `odoo`
- Database: `learnsphere`

---

## ✅ First-Time Setup Checklist

After starting server for first time:

- [ ] Can access http://localhost:8069
- [ ] Can login with admin credentials
- [ ] Go to eLearning → Courses (see empty list)
- [ ] Go to eLearning → Lessons (see empty list)
- [ ] Go to eLearning → Dashboard
- [ ] Create a test course
- [ ] Add a test lesson
- [ ] Publish the course
- [ ] Visit http://localhost:8069/courses
- [ ] See course on catalog
- [ ] Test enrollment
- [ ] View lesson player

---

## 📁 Project Structure

```
D:\Elearning\
├── learnsphere_core/                 ← Main module (48 files)
│   ├── models/                       ← Database models
│   ├── views/                        ← Backend forms
│   ├── templates/                    ← Frontend pages
│   ├── controllers/                  ← Web routes
│   ├── static/                       ← CSS & JavaScript
│   └── security/                     ← Access control
│
├── LOCAL_SETUP_WINDOWS.md            ← Detailed setup guide
├── start-server.bat                  ← Start Odoo
├── init-database.bat                 ← Initialize DB
├── system-check.bat                  ← Check prerequisites
├── docker-compose.yml                ← Docker config
└── [Documentation files...]
```

---

## 🎯 Module Features

**Backend (Admin):**
- ✅ Course management
- ✅ Lesson management (4 types)
- ✅ Quiz builder
- ✅ Student enrollment
- ✅ Progress tracking
- ✅ Badge system
- ✅ Analytics dashboard

**Frontend (Learner):**
- ✅ Course catalog
- ✅ Course details
- ✅ Lesson player
- ✅ Quiz interface
- ✅ My courses dashboard
- ✅ Profile & achievements
- ✅ Mobile responsive

---

## 🔧 Troubleshooting

### Server won't start
```powershell
# Check if port 8069 is in use
netstat -ano | findstr :8069

# If in use, kill process:
taskkill /PID <PID> /F

# Or use different port in C:\odoo17\odoo.conf:
http_port = 8070
```

### Database connection error
```powershell
# Check PostgreSQL is running
Get-Service PostgreSQL-x64-* | Start-Service

# Check user exists
psql -U postgres -c "\du"

# Reset password
psql -U postgres -c "ALTER USER odoo WITH PASSWORD 'odoo';"
```

### Module not loading
```powershell
# Restart Odoo:
# 1. Press Ctrl+C to stop
# 2. Run start-server.bat again

# In web interface:
# 1. Go to Apps
# 2. Click "Update Apps List"
# 3. Search for "LearnSphere"
# 4. Install or Upgrade
```

### Python module import errors
```powershell
# Reinstall dependencies
cd C:\odoo17\odoo-bin
pip install --no-cache-dir -r requirements.txt
pip install --upgrade setuptools wheel
```

---

## 📊 Testing the Application

### Minimal Test (10 minutes)
1. Login as admin
2. Create 1 course
3. Add 1 lesson
4. Publish
5. Visit /courses
6. Enroll and view

### Full Test (1 hour)
1. Create 2 courses (different categories)
2. Add 5 lessons (mix types)
3. Create 2 quizzes
4. Create 3 test users
5. Enroll users
6. Take quizzes
7. Check points/badges
8. View dashboard
9. Check progress
10. Test reviews

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `LOCAL_SETUP_WINDOWS.md` | Detailed Windows installation guide |
| `DEPLOYMENT_GUIDE.md` | Production deployment guide |
| `FEATURE_SHOWCASE.md` | UI/UX documentation |
| `FILE_INDEX.md` | Complete file listing |
| `COMPLETE_SUMMARY.md` | Project overview |

---

## 🆘 Getting Help

1. **Check the Troubleshooting section** in LOCAL_SETUP_WINDOWS.md
2. **Review Odoo logs** in the PowerShell console where server runs
3. **Check PostgreSQL** is running: `psql --version`
4. **Check Python** is working: `python --version`
5. **Verify connectivity** with: `system-check.bat`

---

## ⏭️ Next Steps After Setup

### Day 1: Get Familiar
- Create test courses
- Explore admin interface
- Create test content
- Test student experience

### Day 2: Advanced Testing
- Test quiz system
- Test user enrollment
- Verify points/badges
- Check progress tracking

### Day 3: Production Ready
- Create real courses
- Import actual content
- Setup access control
- Configure pricing (if needed)

### Week 2: Go Live
- Train instructors
- Onboard students
- Monitor performance
- Gather feedback

---

## 🎓 Learning Resources

- **Odoo Docs:** https://www.odoo.com/documentation/17.0/
- **PostgreSQL Help:** https://www.postgresql.org/docs/15/
- **Python Docs:** https://docs.python.org/3/
- **LearnSphere Code:** All files in `learnsphere_core/`

---

## 📝 Key Files Reference

| File | Purpose |
|------|---------|
| `learnsphere_core/models/course.py` | Course database model |
| `learnsphere_core/models/lesson.py` | Lesson content model |
| `learnsphere_core/models/quiz.py` | Quiz system model |
| `learnsphere_core/controllers/main.py` | Web routes (13 endpoints) |
| `learnsphere_core/templates/course_templates.xml` | Catalog + detail pages |
| `learnsphere_core/templates/lesson_templates.xml` | Lesson player |
| `learnsphere_core/templates/quiz_templates.xml` | Quiz interface |
| `learnsphere_core/static/src/css/learnsphere.css` | Styling |
| `learnsphere_core/static/src/js/learnsphere.js` | Interactions |

---

## 🎉 You're Ready!

Follow the setup steps above and you'll have a fully functional eLearning management system running locally.

**Let's go!** 🚀

---

**Need help?** Check `LOCAL_SETUP_WINDOWS.md` for detailed instructions.
