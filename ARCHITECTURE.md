# LearnSphere Platform - System Architecture Document

## 1. Platform Overview

LearnSphere is an Odoo-based eLearning platform with two main interfaces:
- **Instructor/Admin Backoffice**: Course creation, management, and reporting
- **Learner Website**: Course browsing, learning, and progress tracking

---

## 2. Module Structure

### 2.1 Core Module: `learnsphere_core`
The foundation module containing all base models, security, and core logic.

```
learnsphere_core/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── course.py
│   ├── lesson.py
│   ├── quiz.py
│   ├── quiz_question.py
│   ├── quiz_attempt.py
│   ├── progress.py
│   ├── badge.py
│   ├── review.py
│   └── attendee.py
├── views/
│   ├── course_views.xml
│   ├── lesson_views.xml
│   ├── quiz_views.xml
│   ├── badge_views.xml
│   ├── review_views.xml
│   ├── progress_views.xml
│   ├── attendee_views.xml
│   ├── dashboard_views.xml
│   └── menu_views.xml
├── wizard/
│   ├── __init__.py
│   └── attendee_wizard.py
├── security/
│   ├── ir.model.access.csv
│   └── security_groups.xml
├── data/
│   ├── badge_data.xml
│   └── sequence_data.xml
├── controllers/
│   ├── __init__.py
│   └── main.py
├── static/
│   └── src/
│       ├── js/
│       ├── css/
│       └── img/
└── templates/
    ├── course_templates.xml
    ├── lesson_templates.xml
    ├── quiz_templates.xml
    ├── dashboard_templates.xml
    └── layout_templates.xml
```

---

## 3. Database Models Design

### 3.1 Course Model (`learnsphere.course`)

| Field Name | Type | Description |
|------------|------|-------------|
| name | Char | Course title (required) |
| code | Char | Unique course code (auto-generated) |
| description | Html | Course description |
| image | Binary | Course cover image |
| instructor_id | Many2one (res.users) | Course instructor |
| category_id | Many2one (learnsphere.category) | Course category |
| tag_ids | Many2many (learnsphere.tag) | Course tags |
| lesson_ids | One2many (learnsphere.lesson) | Course lessons |
| duration | Float | Estimated duration in hours |
| difficulty_level | Selection | beginner/intermediate/advanced |
| **Visibility & Access** |
| visibility | Selection | public/members/enrolled |
| access_type | Selection | free/paid |
| price | Float | Course price (if paid) |
| **Publishing** |
| state | Selection | draft/published/archived |
| is_published | Boolean | Published flag |
| publish_date | Datetime | Publication date |
| **Statistics** |
| total_enrollments | Integer | Computed enrollment count |
| average_rating | Float | Computed average rating |
| completion_rate | Float | Computed completion percentage |

**Business Rules:**
- Course can only be published if it has at least one lesson
- Visibility controls who can SEE the course in catalog
- Access type controls who can ENROLL/ACCESS content
- Only instructors or admins can create/edit courses

---

### 3.2 Lesson Model (`learnsphere.lesson`)

| Field Name | Type | Description |
|------------|------|-------------|
| name | Char | Lesson title (required) |
| sequence | Integer | Display order |
| course_id | Many2one (learnsphere.course) | Parent course |
| lesson_type | Selection | video/document/image/quiz |
| description | Text | Lesson description |
| duration | Float | Estimated duration (minutes) |
| **Content Fields** |
| video_url | Char | Video embed URL |
| video_file | Binary | Uploaded video file |
| document_file | Binary | Document attachment |
| document_filename | Char | Document filename |
| image_file | Binary | Image content |
| quiz_id | Many2one (learnsphere.quiz) | Linked quiz |
| **Access Control** |
| is_preview | Boolean | Free preview lesson |
| allow_download | Boolean | Allow document download |
| **Tracking** |
| is_mandatory | Boolean | Required for completion |

**Business Rules:**
- Lessons are ordered by sequence within course
- Quiz-type lessons link to quiz model
- Preview lessons accessible without enrollment
- Download control for document-type lessons

---

### 3.3 Quiz Model (`learnsphere.quiz`)

| Field Name | Type | Description |
|------------|------|-------------|
| name | Char | Quiz title |
| course_id | Many2one (learnsphere.course) | Parent course |
| lesson_id | Many2one (learnsphere.lesson) | Linked lesson |
| question_ids | One2many (learnsphere.quiz.question) | Quiz questions |
| time_limit | Integer | Time limit in minutes (0=unlimited) |
| passing_score | Float | Minimum passing percentage |
| max_attempts | Integer | Maximum attempts allowed (0=unlimited) |
| **Reward Configuration** |
| points_first_attempt | Integer | Points for passing on 1st attempt |
| points_second_attempt | Integer | Points for passing on 2nd attempt |
| points_third_plus | Integer | Points for passing on 3rd+ attempt |
| show_correct_answers | Boolean | Show answers after completion |
| shuffle_questions | Boolean | Randomize question order |

**Business Rules:**
- Points decrease with more attempts (gamification)
- Quiz must have at least one question to be valid
- Passing score determines quiz completion status

---

### 3.4 Quiz Question Model (`learnsphere.quiz.question`)

| Field Name | Type | Description |
|------------|------|-------------|
| quiz_id | Many2one (learnsphere.quiz) | Parent quiz |
| sequence | Integer | Question order |
| question_text | Text | Question content |
| question_type | Selection | single_choice/multiple_choice |
| option_ids | One2many (learnsphere.quiz.option) | Answer options |
| points | Integer | Question points value |
| explanation | Text | Answer explanation |

---

### 3.5 Quiz Option Model (`learnsphere.quiz.option`)

| Field Name | Type | Description |
|------------|------|-------------|
| question_id | Many2one (learnsphere.quiz.question) | Parent question |
| option_text | Char | Option content |
| is_correct | Boolean | Correct answer flag |
| sequence | Integer | Display order |

---

### 3.6 Quiz Attempt Model (`learnsphere.quiz.attempt`)

| Field Name | Type | Description |
|------------|------|-------------|
| quiz_id | Many2one (learnsphere.quiz) | Attempted quiz |
| user_id | Many2one (res.users) | Learner |
| attempt_number | Integer | Attempt sequence |
| start_time | Datetime | Attempt start |
| end_time | Datetime | Attempt end |
| answer_ids | One2many (learnsphere.quiz.answer) | User answers |
| score | Float | Achieved score percentage |
| points_earned | Integer | Points earned |
| state | Selection | in_progress/completed/passed/failed |

**Business Rules:**
- Track each attempt separately
- Calculate points based on attempt number
- First attempt = max points, decreasing thereafter

---

### 3.7 Quiz Answer Model (`learnsphere.quiz.answer`)

| Field Name | Type | Description |
|------------|------|-------------|
| attempt_id | Many2one (learnsphere.quiz.attempt) | Parent attempt |
| question_id | Many2one (learnsphere.quiz.question) | Answered question |
| selected_option_ids | Many2many (learnsphere.quiz.option) | Selected options |
| is_correct | Boolean | Computed correctness |

---

### 3.8 Progress Model (`learnsphere.progress`)

| Field Name | Type | Description |
|------------|------|-------------|
| user_id | Many2one (res.users) | Learner |
| course_id | Many2one (learnsphere.course) | Enrolled course |
| lesson_id | Many2one (learnsphere.lesson) | Current/completed lesson |
| completion_percentage | Float | Overall course progress |
| completed_lesson_ids | Many2many (learnsphere.lesson) | Completed lessons |
| state | Selection | enrolled/in_progress/completed |
| enrollment_date | Datetime | Enrollment timestamp |
| completion_date | Datetime | Completion timestamp |
| last_accessed | Datetime | Last access time |
| total_time_spent | Float | Total learning time |

**Business Rules:**
- Progress calculated: (completed mandatory lessons / total mandatory lessons) * 100
- Course completed when all mandatory lessons done and quizzes passed
- Non-mandatory lessons don't affect completion percentage

---

### 3.9 Badge Model (`learnsphere.badge`)

| Field Name | Type | Description |
|------------|------|-------------|
| name | Char | Badge name |
| description | Text | Badge description |
| image | Binary | Badge icon |
| badge_type | Selection | completion/points/streak/special |
| points_required | Integer | Points threshold (if points-based) |
| courses_required | Integer | Courses to complete (if completion-based) |
| is_active | Boolean | Badge availability |

---

### 3.10 User Badge Model (`learnsphere.user.badge`)

| Field Name | Type | Description |
|------------|------|-------------|
| user_id | Many2one (res.users) | Badge holder |
| badge_id | Many2one (learnsphere.badge) | Earned badge |
| earned_date | Datetime | Award date |
| course_id | Many2one (learnsphere.course) | Related course (optional) |

---

### 3.11 Review Model (`learnsphere.review`)

| Field Name | Type | Description |
|------------|------|-------------|
| course_id | Many2one (learnsphere.course) | Reviewed course |
| user_id | Many2one (res.users) | Reviewer |
| rating | Selection | 1-5 star rating |
| review_text | Text | Review content |
| create_date | Datetime | Review date |
| is_verified | Boolean | Verified purchaser flag |
| helpful_count | Integer | Helpful votes |

**Business Rules:**
- Only enrolled users can review
- One review per user per course
- Must complete at least 25% of course to review

---

### 3.12 Course Attendee Model (`learnsphere.attendee`)

| Field Name | Type | Description |
|------------|------|-------------|
| course_id | Many2one (learnsphere.course) | Course |
| user_id | Many2one (res.users) | Attendee |
| enrollment_type | Selection | self/invited/purchased |
| enrollment_date | Datetime | Enrollment date |
| expiry_date | Datetime | Access expiry (optional) |
| state | Selection | active/expired/suspended |

---

### 3.13 Course Category Model (`learnsphere.category`)

| Field Name | Type | Description |
|------------|------|-------------|
| name | Char | Category name |
| parent_id | Many2one (learnsphere.category) | Parent category |
| child_ids | One2many (learnsphere.category) | Subcategories |
| sequence | Integer | Display order |
| image | Binary | Category image |

---

### 3.14 Course Tag Model (`learnsphere.tag`)

| Field Name | Type | Description |
|------------|------|-------------|
| name | Char | Tag name |
| color | Integer | Tag color index |

---

### 3.15 Extended User Model (`res.users` extension)

| Field Name | Type | Description |
|------------|------|-------------|
| learner_points | Integer | Total points earned |
| learner_level | Selection | Computed level |
| badge_ids | One2many (learnsphere.user.badge) | Earned badges |
| enrolled_course_ids | Many2many (learnsphere.course) | Enrolled courses |
| completed_course_ids | Many2many (learnsphere.course) | Completed courses |

---

## 4. Model Relationships Diagram

```
                    ┌─────────────────┐
                    │  res.users      │
                    │  (Learner/      │
                    │   Instructor)   │
                    └────────┬────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ learnsphere.    │ │ learnsphere.    │ │ learnsphere.    │
│ progress        │ │ review          │ │ user.badge      │
└────────┬────────┘ └────────┬────────┘ └────────┬────────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ learnsphere.    │◄──────┐
                    │ course          │       │
                    └────────┬────────┘       │
                             │                │
          ┌──────────────────┼────────────────┤
          │                  │                │
          ▼                  ▼                ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ learnsphere.    │ │ learnsphere.    │ │ learnsphere.    │
│ lesson          │ │ attendee        │ │ category        │
└────────┬────────┘ └─────────────────┘ └─────────────────┘
         │
         │ (if lesson_type='quiz')
         ▼
┌─────────────────┐
│ learnsphere.    │
│ quiz            │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ learnsphere.    │
│ quiz.question   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ learnsphere.    │
│ quiz.option     │
└─────────────────┘

┌─────────────────┐
│ learnsphere.    │
│ quiz.attempt    │──────► quiz.answer
└─────────────────┘
```

---

## 5. Business Rules & Workflows

### 5.1 Course Visibility vs Access Control

| Visibility | Who Can See | Access Type | Who Can Enroll |
|------------|-------------|-------------|----------------|
| public | Everyone | free | Anyone (auto-enroll) |
| public | Everyone | paid | Anyone (after purchase) |
| members | Logged-in users | free | Logged-in users |
| members | Logged-in users | paid | Logged-in users (after purchase) |
| enrolled | Only enrolled users | free | By invitation only |
| enrolled | Only enrolled users | paid | By invitation + purchase |

### 5.2 Course Publishing Workflow

```
DRAFT ──────► PUBLISHED ──────► ARCHIVED
  ▲               │                 │
  │               │                 │
  └───────────────┴─────────────────┘
              (can revert)
```

**Publishing Requirements:**
1. Course must have at least 1 lesson
2. All quiz-type lessons must have valid quizzes
3. Course must have title, description, and image
4. Instructor must confirm content is ready

### 5.3 Quiz Attempt & Reward Logic

```python
def calculate_quiz_points(attempt_number, quiz, passed):
    if not passed:
        return 0
    
    if attempt_number == 1:
        return quiz.points_first_attempt  # e.g., 100 points
    elif attempt_number == 2:
        return quiz.points_second_attempt  # e.g., 75 points
    else:
        return quiz.points_third_plus  # e.g., 50 points
```

### 5.4 Progress Calculation Logic

```python
def calculate_course_progress(user_id, course_id):
    mandatory_lessons = course.lesson_ids.filtered(lambda l: l.is_mandatory)
    completed_lessons = progress.completed_lesson_ids.filtered(
        lambda l: l.is_mandatory
    )
    
    if not mandatory_lessons:
        return 100.0 if all_lessons_completed else 0.0
    
    return (len(completed_lessons) / len(mandatory_lessons)) * 100
```

### 5.5 Lesson Completion Rules

| Lesson Type | Completion Criteria |
|-------------|---------------------|
| video | Video watched to 90%+ OR marked complete |
| document | Document opened/viewed |
| image | Image viewed |
| quiz | Quiz passed (score >= passing_score) |

### 5.6 Badge Assignment Rules

| Badge Type | Trigger Condition |
|------------|-------------------|
| First Course | Complete first course |
| Course Master | Complete 5 courses |
| Quiz Champion | Pass 10 quizzes on first attempt |
| Point Collector | Reach 1000 points |
| Perfect Score | Score 100% on any quiz |
| Dedicated Learner | 7-day learning streak |

### 5.7 Learner Level Calculation

| Level | Points Required |
|-------|-----------------|
| Beginner | 0 - 499 |
| Intermediate | 500 - 1499 |
| Advanced | 1500 - 2999 |
| Expert | 3000 - 4999 |
| Master | 5000+ |

---

## 6. Security Groups

### 6.1 Group Hierarchy

```
base.group_user (Internal User)
    │
    ├── learnsphere.group_learner
    │       └── Can view published courses, enroll, learn, submit reviews
    │
    ├── learnsphere.group_instructor
    │       └── Can create/edit own courses, view own course analytics
    │
    └── learnsphere.group_admin
            └── Full access to all features, user management, system config
```

### 6.2 Record Rules

| Model | Group | Rule |
|-------|-------|------|
| course | learner | See published courses matching visibility |
| course | instructor | Full access to own courses |
| lesson | learner | See lessons of enrolled courses |
| progress | learner | Own progress only |
| review | learner | Read all, write own only |
| quiz.attempt | learner | Own attempts only |

---

## 7. Development Order & Dependencies

### Phase 1: Foundation (Priority: CRITICAL)
1. **learnsphere_core module setup**
   - __manifest__.py with dependencies
   - __init__.py files
   - Security groups (security_groups.xml)
   - Base access rights (ir.model.access.csv)

### Phase 2: Core Models (Priority: HIGH)
2. **Category & Tag models** (no dependencies)
3. **Course model** (depends on: category, tag, res.users)
4. **Lesson model** (depends on: course)

### Phase 3: Quiz System (Priority: HIGH)
5. **Quiz model** (depends on: course)
6. **Quiz Question model** (depends on: quiz)
7. **Quiz Option model** (depends on: question)
8. **Quiz Attempt & Answer models** (depends on: quiz, question, option)

### Phase 4: Enrollment & Progress (Priority: HIGH)
9. **Attendee model** (depends on: course, res.users)
10. **Progress model** (depends on: course, lesson, res.users)
11. **User extension** (depends on: progress, badge)

### Phase 5: Gamification (Priority: MEDIUM)
12. **Badge model** (no dependencies)
13. **User Badge model** (depends on: badge, res.users)
14. **Points calculation engine** (depends on: quiz.attempt)

### Phase 6: Social Features (Priority: MEDIUM)
15. **Review model** (depends on: course, res.users, progress)

### Phase 7: Backend Views (Priority: HIGH)
16. **Course views** (form, list, kanban)
17. **Lesson views** (form, list with drag-drop ordering)
18. **Quiz views** (form with question builder)
19. **Attendee wizard**
20. **Progress views & reporting**
21. **Menu structure**

### Phase 8: Website/Learner Side (Priority: HIGH)
22. **Website controllers**
23. **Course catalog template**
24. **Course detail template**
25. **Lesson player (video/document/image/quiz)**
26. **Learner dashboard (My Courses)**
27. **Quiz interface (one question per page)**
28. **Progress tracking UI**
29. **Review submission**
30. **Points/badge popups**

### Phase 9: Reporting Dashboard (Priority: MEDIUM)
31. **Course analytics**
32. **Learner statistics**
33. **Revenue reports (if paid courses)**

---

## 8. API Endpoints (Website Controllers)

| Endpoint | Method | Description |
|----------|--------|-------------|
| /courses | GET | Course catalog |
| /courses/<id> | GET | Course detail |
| /courses/<id>/enroll | POST | Enroll in course |
| /my/courses | GET | Learner dashboard |
| /lesson/<id> | GET | Lesson player |
| /lesson/<id>/complete | POST | Mark lesson complete |
| /quiz/<id>/start | POST | Start quiz attempt |
| /quiz/<id>/submit | POST | Submit quiz answers |
| /course/<id>/review | POST | Submit review |
| /my/profile | GET | User profile with points/badges |

---

## 9. Performance Considerations

### 9.1 Computed Fields Strategy
- Use `store=True` for frequently accessed computed fields
- Cache progress percentage at course level
- Denormalize enrollment count for catalog display

### 9.2 Indexing
- Index on course.state for catalog queries
- Index on progress.user_id + course_id
- Index on quiz_attempt.user_id + quiz_id

### 9.3 Low-Resource Optimization
- Lazy load video content
- Paginate course catalog (12 per page)
- Compress badge images on upload
- Use CDN for static assets if possible

---

## 10. File Naming Conventions

| File Type | Convention | Example |
|-----------|------------|---------|
| Model | singular, lowercase | course.py |
| View | model_views.xml | course_views.xml |
| Template | model_templates.xml | course_templates.xml |
| Wizard | wizard_name.py | attendee_wizard.py |
| Controller | main.py or feature_controller.py | main.py |

---

## 11. Next Steps for Agent 2 (Backend Development)

1. Create learnsphere_core module structure
2. Implement security groups
3. Create models in dependency order:
   - category.py, tag.py
   - course.py
   - lesson.py
   - quiz.py, quiz_question.py, quiz_option.py
   - quiz_attempt.py, quiz_answer.py
   - attendee.py
   - progress.py
   - badge.py, user_badge.py
   - review.py
   - res_users.py (extension)
4. Create backend views
5. Implement attendee wizard
6. Add base data (badges, sequences)

---

*Document Version: 1.0*
*Created by: Agent 1 - Architecture and Planning Agent*
*Platform: LearnSphere eLearning*
