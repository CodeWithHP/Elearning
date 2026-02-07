# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LearnSphereQuiz(models.Model):
    """Quiz Model for Assessments"""
    
    _name = 'learnsphere.quiz'
    _description = 'Quiz'
    _order = 'name'

    name = fields.Char(
        string='Quiz Title',
        required=True,
        translate=True,
    )
    description = fields.Text(
        string='Description',
        translate=True,
    )
    course_id = fields.Many2one(
        comodel_name='learnsphere.course',
        string='Course',
        required=True,
        ondelete='cascade',
    )
    lesson_id = fields.Many2one(
        comodel_name='learnsphere.lesson',
        string='Linked Lesson',
        domain="[('course_id', '=', course_id), ('lesson_type', '=', 'quiz')]",
    )
    question_ids = fields.One2many(
        comodel_name='learnsphere.quiz.question',
        inverse_name='quiz_id',
        string='Questions',
    )
    attempt_ids = fields.One2many(
        comodel_name='learnsphere.quiz.attempt',
        inverse_name='quiz_id',
        string='Attempts',
    )

    # Quiz Settings
    time_limit = fields.Integer(
        string='Time Limit (Minutes)',
        default=0,
        help='Time limit in minutes. 0 = unlimited',
    )
    passing_score = fields.Float(
        string='Passing Score (%)',
        default=70.0,
        help='Minimum percentage to pass the quiz',
    )
    max_attempts = fields.Integer(
        string='Maximum Attempts',
        default=0,
        help='Maximum number of attempts allowed. 0 = unlimited',
    )

    # Reward Configuration (Attempt-based points)
    points_first_attempt = fields.Integer(
        string='Points (1st Attempt)',
        default=100,
        help='Points awarded for passing on first attempt',
    )
    points_second_attempt = fields.Integer(
        string='Points (2nd Attempt)',
        default=75,
        help='Points awarded for passing on second attempt',
    )
    points_third_plus = fields.Integer(
        string='Points (3rd+ Attempt)',
        default=50,
        help='Points awarded for passing on third or later attempt',
    )

    # Display Settings
    show_correct_answers = fields.Boolean(
        string='Show Correct Answers',
        default=True,
        help='Show correct answers after quiz completion',
    )
    shuffle_questions = fields.Boolean(
        string='Shuffle Questions',
        default=False,
        help='Randomize question order for each attempt',
    )
    shuffle_options = fields.Boolean(
        string='Shuffle Options',
        default=False,
        help='Randomize option order for each question',
    )
    one_question_per_page = fields.Boolean(
        string='One Question Per Page',
        default=True,
        help='Display one question at a time',
    )

    # Computed Fields
    question_count = fields.Integer(
        string='Question Count',
        compute='_compute_question_count',
        store=True,
    )
    total_points = fields.Integer(
        string='Total Points',
        compute='_compute_total_points',
        store=True,
    )
    attempt_count = fields.Integer(
        string='Attempt Count',
        compute='_compute_attempt_count',
    )

    # Active
    active = fields.Boolean(
        string='Active',
        default=True,
    )

    @api.depends('question_ids')
    def _compute_question_count(self):
        """Compute total number of questions"""
        for quiz in self:
            quiz.question_count = len(quiz.question_ids)

    @api.depends('question_ids', 'question_ids.points')
    def _compute_total_points(self):
        """Compute total points available in quiz"""
        for quiz in self:
            quiz.total_points = sum(q.points for q in quiz.question_ids)

    def _compute_attempt_count(self):
        """Compute total attempt count"""
        for quiz in self:
            quiz.attempt_count = len(quiz.attempt_ids)

    @api.constrains('passing_score')
    def _check_passing_score(self):
        """Validate passing score is between 0 and 100"""
        for quiz in self:
            if quiz.passing_score < 0 or quiz.passing_score > 100:
                raise ValidationError(_("Passing score must be between 0 and 100."))

    def calculate_points_for_attempt(self, attempt_number, passed):
        """Calculate points based on attempt number
        
        Args:
            attempt_number: Which attempt this is (1, 2, 3, etc.)
            passed: Whether the quiz was passed
            
        Returns:
            Integer points earned
        """
        self.ensure_one()
        if not passed:
            return 0
        
        if attempt_number == 1:
            return self.points_first_attempt
        elif attempt_number == 2:
            return self.points_second_attempt
        else:
            return self.points_third_plus

    def get_user_attempt_count(self, user_id):
        """Get number of attempts by a specific user"""
        self.ensure_one()
        return self.env['learnsphere.quiz.attempt'].search_count([
            ('quiz_id', '=', self.id),
            ('user_id', '=', user_id),
            ('state', 'in', ['completed', 'passed', 'failed']),
        ])

    def can_user_attempt(self, user_id):
        """Check if user can make another attempt"""
        self.ensure_one()
        if self.max_attempts == 0:
            return True
        return self.get_user_attempt_count(user_id) < self.max_attempts

    def has_user_passed(self, user_id):
        """Check if user has already passed this quiz"""
        self.ensure_one()
        return self.env['learnsphere.quiz.attempt'].search_count([
            ('quiz_id', '=', self.id),
            ('user_id', '=', user_id),
            ('state', '=', 'passed'),
        ]) > 0
