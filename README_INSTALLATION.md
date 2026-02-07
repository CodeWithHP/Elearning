# LearnSphere LMS - Installation & Testing Guide

## Quick Start with Docker

### 1. Start Odoo (First Time)
```powershell
cd D:\Elearning
docker-compose up -d
```

Wait 30-60 seconds for Odoo to start.

### 2. Access Odoo
Open browser: **http://localhost:8069**

#### First Login:
- **Email:** admin
- **Password:** admin
- **Database:** Create new database named `learnsphere`

### 3. Install LearnSphere Module
1. After database creation, you'll see the Apps menu
2. Click "Apps" in top menu
3. Remove "Apps" filter
4. Search for "LearnSphere"
5. Click "Install" button

### 4. Start Using LearnSphere

#### As Administrator/Instructor:
1. Go to "eLearning" menu (top bar)
2. Create Categories: eLearning → Configuration → Categories
3. Create Tags: eLearning → Configuration → Tags
4. Create Course: eLearning → Courses → Create
5. Add Lessons to course
6. Create Quizzes
7. Click "Publish" button

#### As Learner:
1. Go to Website (top-right icon)
2. Click "Courses" menu
3. Browse and enroll in courses
4. Start learning!

---

## Testing Checklist

### Backend Testing
- [ ] Create category
- [ ] Create course
- [ ] Add video lesson (YouTube URL)
- [ ] Add document lesson
- [ ] Create quiz with questions
- [ ] Publish course
- [ ] Use "Add Attendees" wizard
- [ ] View reporting dashboard

### Website Testing
- [ ] Browse course catalog
- [ ] View course details
- [ ] Enroll in course
- [ ] Open lesson player
- [ ] Complete a lesson
- [ ] Take a quiz
- [ ] Check My Courses dashboard
- [ ] Submit course review
- [ ] View points & badges in profile

---

## Stopping & Restarting

### Stop Odoo:
```powershell
docker-compose down
```

### Restart Odoo:
```powershell
docker-compose up -d
```

### View Logs:
```powershell
docker-compose logs -f web
```

### Reset Everything (Clean Install):
```powershell
docker-compose down -v
docker-compose up -d
```

---

## Troubleshooting

### Module not showing in Apps?
1. Go to Apps menu
2. Click "Update Apps List" (top-right menu)
3. Search again for "LearnSphere"

### Port 8069 already in use?
Edit `docker-compose.yml` and change port:
```yaml
ports:
  - "8070:8069"  # Use port 8070 instead
```

### Need to restart Odoo after code changes?
```powershell
docker-compose restart web
```

---

## Default Credentials
- **Username:** admin
- **Password:** admin
- **Database:** learnsphere (you create on first run)

---

## Access URLs
- **Backend:** http://localhost:8069
- **Website:** http://localhost:8069 (click Website icon after login)
- **Database Manager:** http://localhost:8069/web/database/manager
