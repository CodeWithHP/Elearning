# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
from datetime import datetime


class LearnSphereQuizAttempt(models.Model):
    """Quiz Attempt Model for Tracking User Quiz Sessions"""
    
    _name = 'learnsphere.quiz.attempt'
    _description = 'Quiz Attempt'
    _order = 'create_date desc'

    quiz_id = fields.Many2one(
        comodel_name='learnsphere.quiz',
        string='Quiz',
        required=True,
        ondelete='cascade',
    )
    user_id = fields.Many2one(
        comodel_name='res.users',
        string='Learner',
        required=True,
        default=lambda self: self.env.user,
    )
    attempt_number = fields.Integer(
        string='Attempt Number',
        readonly=True,
    )
    start_time = fields.Datetime(
        string='Start Time',
        default=fields.Datetime.now,
        readonly=True,
    )
    end_time = fields.Datetime(
        string='End Time',
        readonly=True,
    )
    time_spent = fields.Float(
        string='Time Spent (Minutes)',
        compute='_compute_time_spent',
        store=True,
    )
    answer_ids = fields.One2many(
        comodel_name='learnsphere.quiz.answer',
        inverse_name='attempt_id',
        string='Answers',
    )
    
    # Scoring
    score = fields.Float(
        string='Score (%)',
        readonly=True,
    )
    points_earned = fields.Integer(
        string='Points Earned',
        readonly=True,
    )
    correct_count = fields.Integer(
        string='Correct Answers',
        readonly=True,
    )
    total_questions = fields.Integer(
        string='Total Questions',
        readonly=True,
    )

    # State
    state = fields.Selection(
        selection=[
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('passed', 'Passed'),
            ('failed', 'Failed'),
        ],
        string='Status',
        default='in_progress',
        readonly=True,
    )

    # Related fields
    course_id = fields.Many2one(
        related='quiz_id.course_id',
        string='Course',
        store=True,
    )
    passing_score = fields.Float(
        related='quiz_id.passing_score',
        string='Passing Score',
    )

    @api.depends('start_time', 'end_time')
    def _compute_time_spent(self):
        """Calculate time spent on attempt"""
        for attempt in self:
            if attempt.start_time and attempt.end_time:
                delta = attempt.end_time - attempt.start_time
                attempt.time_spent = delta.total_seconds() / 60
            else:
                attempt.time_spent = 0

    @api.model_create_multi
    def create(self, vals_list):
        """Set attempt number on creation"""
        for vals in vals_list:
            quiz_id = vals.get('quiz_id')
            user_id = vals.get('user_id', self.env.user.id)
            
            if quiz_id and user_id:
                quiz = self.env['learnsphere.quiz'].browse(quiz_id)
                
                # Check if user can attempt
                if not quiz.can_user_attempt(user_id):
                    raise UserError(
                        _("Maximum attempts (%s) reached for this quiz.") % quiz.max_attempts
                    )
                
                # Calculate attempt number
                attempt_count = self.search_count([
                    ('quiz_id', '=', quiz_id),
                    ('user_id', '=', user_id),
                ])
                vals['attempt_number'] = attempt_count + 1
                vals['total_questions'] = quiz.question_count
        
        return super().create(vals_list)

    def submit_attempt(self):
        """Submit and score the quiz attempt"""
        self.ensure_one()
        
        if self.state != 'in_progress':
            raise UserError(_("This attempt has already been submitted."))
        
        # Calculate score
        correct = 0
        total = len(self.quiz_id.question_ids)
        
        for answer in self.answer_ids:
            if answer.is_correct:
                correct += 1
        
        score = (correct / total * 100) if total > 0 else 0
        passed = score >= self.quiz_id.passing_score
        
        # Calculate points based on attempt number
        points = self.quiz_id.calculate_points_for_attempt(
            self.attempt_number,
            passed
        )
        
        # Update attempt record
        new_state = 'passed' if passed else 'failed'
        self.write({
            'end_time': datetime.now(),
            'score': score,
            'correct_count': correct,
            'points_earned': points,
            'state': new_state,
        })
        
        # Award points to user if passed
        if passed and points > 0:
            self.user_id.sudo()._add_learner_points(points, self.quiz_id.name)
        
        # Update lesson progress if quiz passed
        if passed:
            self._update_lesson_progress()
        
        return {
            'score': score,
            'passed': passed,
            'points': points,
            'correct': correct,
            'total': total,
        }

    def _update_lesson_progress(self):
        """Update lesson completion when quiz is passed"""
        self.ensure_one()
        lesson = self.quiz_id.lesson_id
        if not lesson:
            return
        
        progress = self.env['learnsphere.progress'].search([
            ('user_id', '=', self.user_id.id),
            ('course_id', '=', self.course_id.id),
        ], limit=1)
        
        if progress:
            progress.complete_lesson(lesson.id)

    def get_current_question_index(self):
        """Get index of current unanswered question"""
        self.ensure_one()
        answered_questions = self.answer_ids.mapped('question_id.id')
        all_questions = self.quiz_id.question_ids.sorted('sequence')
        
        for index, question in enumerate(all_questions):
            if question.id not in answered_questions:
                return index
        
        return len(all_questions)  # All answered
