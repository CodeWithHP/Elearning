# -*- coding: utf-8 -*-
{
    'name': 'LearnSphere Core',
    'version': '17.0.1.0.0',
    'category': 'Website/eLearning',
    'summary': 'Complete eLearning Platform with Course Management, Quizzes, and Progress Tracking',
    'description': """
LearnSphere eLearning Platform
==============================

A comprehensive eLearning solution built on Odoo featuring:

**For Instructors/Admins:**
- Course creation and management
- Lesson management (video, document, image, quiz)
- Quiz builder with multiple question types
- Attendee management with enrollment wizard
- Course publishing with visibility and access controls
- Reporting dashboard

**For Learners:**
- Browse and search published courses
- Enroll in free or paid courses
- Full-screen lesson player
- Interactive quiz interface
- Progress tracking with completion status
- Points and badge gamification system
- Course ratings and reviews

**Key Features:**
- Visibility control (public/members/enrolled)
- Access control (free/paid)
- Attempt-based quiz reward system
- Automated progress calculation
- Badge assignment on achievements
- Low-resource optimized
    """,
    'author': 'LearnSphere Team',
    'website': 'https://www.learnsphere.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'website',
        'portal',
    ],
    'data': [
        # Security
        'security/security_groups.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/sequence_data.xml',
        'data/badge_data.xml',
        
        # Wizards
        'wizard/attendee_wizard_views.xml',
        
        # Views
        'views/category_views.xml',
        'views/tag_views.xml',
        'views/course_views.xml',
        'views/lesson_views.xml',
        'views/quiz_views.xml',
        'views/attendee_views.xml',
        'views/progress_views.xml',
        'views/badge_views.xml',
        'views/review_views.xml',
        'views/dashboard_views.xml',
        'views/menu_views.xml',
        
        # Website Templates
        'templates/layout_templates.xml',
        'templates/course_templates.xml',
        'templates/lesson_templates.xml',
        'templates/quiz_templates.xml',
        'templates/dashboard_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'learnsphere_core/static/src/css/learnsphere.css',
            'learnsphere_core/static/src/js/learnsphere.js',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
    'sequence': 1,
}
