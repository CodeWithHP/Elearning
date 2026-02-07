# -*- coding: utf-8 -*-

from odoo import models, fields, api


class LearnSphereBadge(models.Model):
    """Badge Definition Model for Gamification"""
    
    _name = 'learnsphere.badge'
    _description = 'Badge'
    _order = 'sequence, name'

    name = fields.Char(
        string='Badge Name',
        required=True,
        translate=True,
    )
    description = fields.Text(
        string='Description',
        translate=True,
    )
    image = fields.Binary(
        string='Badge Image',
        attachment=True,
    )
    sequence = fields.Integer(
        string='Sequence',
        default=10,
    )
    
    # Badge Type and Criteria
    badge_type = fields.Selection(
        selection=[
            ('completion', 'Course Completion'),
            ('points', 'Points Milestone'),
            ('quiz', 'Quiz Achievement'),
            ('streak', 'Learning Streak'),
            ('special', 'Special Achievement'),
        ],
        string='Badge Type',
        required=True,
        default='completion',
    )
    
    # Criteria fields
    courses_required = fields.Integer(
        string='Courses Required',
        default=1,
        help='Number of courses to complete (for completion badges)',
    )
    points_required = fields.Integer(
        string='Points Required',
        default=0,
        help='Points threshold (for points badges)',
    )
    quizzes_required = fields.Integer(
        string='Quizzes Required',
        default=0,
        help='Number of quizzes to pass on first attempt (for quiz badges)',
    )
    streak_days = fields.Integer(
        string='Streak Days',
        default=0,
        help='Number of consecutive days (for streak badges)',
    )
    
    # Settings
    is_active = fields.Boolean(
        string='Active',
        default=True,
    )
    is_unique = fields.Boolean(
        string='Unique Badge',
        default=True,
        help='Can only be earned once per user',
    )
    
    # Award tracking
    user_badge_ids = fields.One2many(
        comodel_name='learnsphere.user.badge',
        inverse_name='badge_id',
        string='Awarded To',
    )
    times_awarded = fields.Integer(
        string='Times Awarded',
        compute='_compute_times_awarded',
    )

    def _compute_times_awarded(self):
        """Count how many times badge has been awarded"""
        for badge in self:
            badge.times_awarded = len(badge.user_badge_ids)

    @api.model
    def check_and_award_badges(self, user_id):
        """Check all badge criteria and award eligible badges to user
        
        Args:
            user_id: ID of user to check badges for
        """
        user = self.env['res.users'].browse(user_id)
        active_badges = self.search([('is_active', '=', True)])
        
        for badge in active_badges:
            # Skip if already earned and unique
            if badge.is_unique:
                already_has = self.env['learnsphere.user.badge'].search_count([
                    ('user_id', '=', user_id),
                    ('badge_id', '=', badge.id),
                ])
                if already_has:
                    continue
            
            # Check criteria based on badge type
            earned = False
            
            if badge.badge_type == 'completion':
                earned = badge._check_completion_criteria(user)
            elif badge.badge_type == 'points':
                earned = badge._check_points_criteria(user)
            elif badge.badge_type == 'quiz':
                earned = badge._check_quiz_criteria(user)
            # Streak badges would need scheduled job to track
            
            if earned:
                self.env['learnsphere.user.badge'].create({
                    'user_id': user_id,
                    'badge_id': badge.id,
                })

    def _check_completion_criteria(self, user):
        """Check if user meets course completion criteria"""
        self.ensure_one()
        completed_count = self.env['learnsphere.progress'].search_count([
            ('user_id', '=', user.id),
            ('state', '=', 'completed'),
        ])
        return completed_count >= self.courses_required

    def _check_points_criteria(self, user):
        """Check if user meets points criteria"""
        self.ensure_one()
        return user.learner_points >= self.points_required

    def _check_quiz_criteria(self, user):
        """Check if user has passed enough quizzes on first attempt"""
        self.ensure_one()
        first_attempt_passes = self.env['learnsphere.quiz.attempt'].search_count([
            ('user_id', '=', user.id),
            ('attempt_number', '=', 1),
            ('state', '=', 'passed'),
        ])
        return first_attempt_passes >= self.quizzes_required
