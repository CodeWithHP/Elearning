# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
import logging

_logger = logging.getLogger(__name__)


class ResUsers(models.Model):
    """Extended User Model for Learner Profile"""
    
    _inherit = 'res.users'

    # Learner Profile Fields
    learner_points = fields.Integer(
        string='Total Points',
        default=0,
        help='Total points earned from quizzes and achievements',
    )
    learner_level = fields.Selection(
        selection=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
            ('master', 'Master'),
        ],
        string='Learner Level',
        compute='_compute_learner_level',
        store=True,
    )
    learner_level_progress = fields.Float(
        string='Level Progress (%)',
        compute='_compute_learner_level',
        store=True,
    )
    
    # Relationships
    badge_ids = fields.One2many(
        comodel_name='learnsphere.user.badge',
        inverse_name='user_id',
        string='Earned Badges',
    )
    enrolled_course_ids = fields.Many2many(
        comodel_name='learnsphere.course',
        relation='learnsphere_user_enrolled_course_rel',
        column1='user_id',
        column2='course_id',
        string='Enrolled Courses',
        compute='_compute_enrolled_courses',
    )
    
    # Statistics
    badge_count = fields.Integer(
        string='Badge Count',
        compute='_compute_badge_count',
    )
    enrolled_count = fields.Integer(
        string='Enrolled Courses',
        compute='_compute_course_stats',
    )
    completed_count = fields.Integer(
        string='Completed Courses',
        compute='_compute_course_stats',
    )
    in_progress_count = fields.Integer(
        string='In Progress Courses',
        compute='_compute_course_stats',
    )

    # Bio/Profile
    learner_bio = fields.Text(
        string='Bio',
        help='Short bio displayed on learner profile',
    )

    @api.depends('learner_points')
    def _compute_learner_level(self):
        """Calculate learner level based on points
        
        Level Thresholds:
        - Beginner: 0 - 499
        - Intermediate: 500 - 1499
        - Advanced: 1500 - 2999
        - Expert: 3000 - 4999
        - Master: 5000+
        """
        level_thresholds = [
            (0, 499, 'beginner'),
            (500, 1499, 'intermediate'),
            (1500, 2999, 'advanced'),
            (3000, 4999, 'expert'),
            (5000, float('inf'), 'master'),
        ]
        
        for user in self:
            points = user.learner_points or 0
            
            for min_pts, max_pts, level in level_thresholds:
                if min_pts <= points <= max_pts:
                    user.learner_level = level
                    
                    # Calculate progress within level
                    if max_pts == float('inf'):
                        user.learner_level_progress = 100.0
                    else:
                        level_range = max_pts - min_pts + 1
                        points_in_level = points - min_pts
                        user.learner_level_progress = (points_in_level / level_range) * 100
                    break

    def _compute_badge_count(self):
        """Count earned badges"""
        for user in self:
            user.badge_count = len(user.badge_ids)

    def _compute_enrolled_courses(self):
        """Get all enrolled courses"""
        for user in self:
            attendees = self.env['learnsphere.attendee'].search([
                ('user_id', '=', user.id),
                ('state', '=', 'active'),
            ])
            user.enrolled_course_ids = attendees.mapped('course_id')

    def _compute_course_stats(self):
        """Compute course enrollment statistics"""
        for user in self:
            progress_records = self.env['learnsphere.progress'].search([
                ('user_id', '=', user.id),
            ])
            
            user.enrolled_count = len(progress_records)
            user.completed_count = len(
                progress_records.filtered(lambda p: p.state == 'completed')
            )
            user.in_progress_count = len(
                progress_records.filtered(lambda p: p.state == 'in_progress')
            )

    def _add_learner_points(self, points, source=''):
        """Add points to learner and check for badge awards
        
        Args:
            points: Number of points to add
            source: Description of points source (for logging)
        """
        self.ensure_one()
        if points <= 0:
            return
        
        self.sudo().write({
            'learner_points': self.learner_points + points
        })
        
        _logger.info(
            f"User {self.name} earned {points} points from: {source}. "
            f"Total: {self.learner_points}"
        )
        
        # Check for new badges
        self.env['learnsphere.badge'].check_and_award_badges(self.id)
        
        return True

    def _check_course_completion_badges(self):
        """Check and award course completion badges"""
        self.ensure_one()
        self.env['learnsphere.badge'].check_and_award_badges(self.id)

    def get_learner_dashboard_data(self):
        """Get data for learner dashboard
        
        Returns:
            Dict with dashboard statistics
        """
        self.ensure_one()
        
        # Get enrolled courses with progress
        courses_data = []
        progress_records = self.env['learnsphere.progress'].search([
            ('user_id', '=', self.id),
        ])
        
        for progress in progress_records:
            courses_data.append({
                'course': progress.course_id,
                'progress': progress.completion_percentage,
                'state': progress.state,
                'last_accessed': progress.last_accessed,
            })
        
        return {
            'user': self,
            'points': self.learner_points,
            'level': self.learner_level,
            'level_progress': self.learner_level_progress,
            'badges': self.badge_ids,
            'badge_count': self.badge_count,
            'courses': courses_data,
            'enrolled_count': self.enrolled_count,
            'completed_count': self.completed_count,
            'in_progress_count': self.in_progress_count,
        }

    def get_next_level_points(self):
        """Get points needed for next level"""
        self.ensure_one()
        level_thresholds = {
            'beginner': 500,
            'intermediate': 1500,
            'advanced': 3000,
            'expert': 5000,
            'master': None,  # Max level
        }
        
        if self.learner_level == 'master':
            return 0
        
        target = level_thresholds.get(self.learner_level, 500)
        return max(0, target - self.learner_points)
