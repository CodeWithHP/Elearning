# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import datetime


class LearnSphereProgress(models.Model):
    """Progress Tracking Model for Learner Course Progress"""
    
    _name = 'learnsphere.progress'
    _description = 'Course Progress'
    _order = 'last_accessed desc'
    _rec_name = 'display_name'

    user_id = fields.Many2one(
        comodel_name='res.users',
        string='Learner',
        required=True,
        ondelete='cascade',
    )
    course_id = fields.Many2one(
        comodel_name='learnsphere.course',
        string='Course',
        required=True,
        ondelete='cascade',
    )
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True,
    )

    # Completed Lessons Tracking
    completed_lesson_ids = fields.Many2many(
        comodel_name='learnsphere.lesson',
        relation='learnsphere_progress_lesson_rel',
        column1='progress_id',
        column2='lesson_id',
        string='Completed Lessons',
    )
    current_lesson_id = fields.Many2one(
        comodel_name='learnsphere.lesson',
        string='Current Lesson',
    )

    # Progress Metrics
    completion_percentage = fields.Float(
        string='Progress (%)',
        compute='_compute_completion_percentage',
        store=True,
        digits=(5, 2),
    )
    completed_lessons_count = fields.Integer(
        string='Completed Lessons',
        compute='_compute_completion_percentage',
        store=True,
    )
    total_lessons_count = fields.Integer(
        string='Total Lessons',
        compute='_compute_completion_percentage',
        store=True,
    )

    # State
    state = fields.Selection(
        selection=[
            ('enrolled', 'Enrolled'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
        ],
        string='Status',
        default='enrolled',
        required=True,
    )

    # Timestamps
    enrollment_date = fields.Datetime(
        string='Enrollment Date',
        default=fields.Datetime.now,
    )
    first_access_date = fields.Datetime(
        string='First Access',
    )
    last_accessed = fields.Datetime(
        string='Last Accessed',
    )
    completion_date = fields.Datetime(
        string='Completion Date',
    )
    
    # Time Tracking
    total_time_spent = fields.Float(
        string='Total Time (Hours)',
        default=0.0,
    )

    # Related fields
    instructor_id = fields.Many2one(
        related='course_id.instructor_id',
        string='Instructor',
        store=True,
    )

    @api.depends('user_id', 'course_id')
    def _compute_display_name(self):
        """Compute display name"""
        for progress in self:
            if progress.user_id and progress.course_id:
                progress.display_name = f"{progress.user_id.name} - {progress.course_id.name}"
            else:
                progress.display_name = "New Progress"

    @api.depends('completed_lesson_ids', 'course_id.lesson_ids', 'course_id.lesson_ids.is_mandatory')
    def _compute_completion_percentage(self):
        """Calculate course completion percentage based on mandatory lessons"""
        for progress in self:
            # Get all mandatory lessons
            mandatory_lessons = progress.course_id.lesson_ids.filtered(
                lambda l: l.is_mandatory and l.active
            )
            total = len(mandatory_lessons)
            progress.total_lessons_count = total
            
            if not total:
                # If no mandatory lessons, consider all lessons
                all_lessons = progress.course_id.lesson_ids.filtered(lambda l: l.active)
                total = len(all_lessons)
                completed = len(
                    progress.completed_lesson_ids.filtered(lambda l: l in all_lessons)
                )
            else:
                # Count completed mandatory lessons
                completed = len(
                    progress.completed_lesson_ids.filtered(lambda l: l in mandatory_lessons)
                )
            
            progress.completed_lessons_count = completed
            progress.total_lessons_count = total
            
            if total > 0:
                progress.completion_percentage = (completed / total) * 100
            else:
                progress.completion_percentage = 0.0

    def complete_lesson(self, lesson_id):
        """Mark a lesson as completed
        
        Args:
            lesson_id: ID of the lesson to mark complete
        """
        self.ensure_one()
        lesson = self.env['learnsphere.lesson'].browse(lesson_id)
        
        if lesson.id not in self.completed_lesson_ids.ids:
            self.write({
                'completed_lesson_ids': [(4, lesson.id)],
                'last_accessed': datetime.now(),
            })
            
            # Update state if first lesson
            if self.state == 'enrolled':
                self.state = 'in_progress'
            
            # Check if course is completed
            self._check_course_completion()
        
        return True

    def _check_course_completion(self):
        """Check if all mandatory lessons are completed"""
        self.ensure_one()
        mandatory_lessons = self.course_id.lesson_ids.filtered(
            lambda l: l.is_mandatory and l.active
        )
        
        if not mandatory_lessons:
            mandatory_lessons = self.course_id.lesson_ids.filtered(lambda l: l.active)
        
        completed_mandatory = self.completed_lesson_ids.filtered(
            lambda l: l in mandatory_lessons
        )
        
        if len(completed_mandatory) >= len(mandatory_lessons) and mandatory_lessons:
            # Check if all quiz lessons are passed
            quiz_lessons = mandatory_lessons.filtered(lambda l: l.lesson_type == 'quiz')
            all_quizzes_passed = True
            
            for quiz_lesson in quiz_lessons:
                if quiz_lesson.quiz_id:
                    if not quiz_lesson.quiz_id.has_user_passed(self.user_id.id):
                        all_quizzes_passed = False
                        break
            
            if all_quizzes_passed:
                self._mark_course_completed()

    def _mark_course_completed(self):
        """Mark course as completed and trigger rewards"""
        self.ensure_one()
        if self.state != 'completed':
            self.write({
                'state': 'completed',
                'completion_date': datetime.now(),
                'completion_percentage': 100.0,
            })
            
            # Award course completion badge/points
            self.user_id.sudo()._check_course_completion_badges()
        
        return True

    def update_last_accessed(self):
        """Update last accessed timestamp"""
        self.ensure_one()
        vals = {'last_accessed': datetime.now()}
        
        if not self.first_access_date:
            vals['first_access_date'] = datetime.now()
        
        if self.state == 'enrolled':
            vals['state'] = 'in_progress'
        
        self.write(vals)
        return True

    def add_time_spent(self, minutes):
        """Add time spent on course
        
        Args:
            minutes: Time in minutes to add
        """
        self.ensure_one()
        hours = minutes / 60
        self.total_time_spent = self.total_time_spent + hours
        return True

    @api.model
    def get_user_progress(self, user_id, course_id):
        """Get or create progress record for user and course"""
        progress = self.search([
            ('user_id', '=', user_id),
            ('course_id', '=', course_id),
        ], limit=1)
        
        if not progress:
            progress = self.create({
                'user_id': user_id,
                'course_id': course_id,
            })
        
        return progress

    _sql_constraints = [
        (
            'unique_user_course',
            'UNIQUE(user_id, course_id)',
            'Only one progress record per user per course!'
        ),
    ]
