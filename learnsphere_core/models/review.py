# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LearnSphereReview(models.Model):
    """Course Review and Rating Model"""
    
    _name = 'learnsphere.review'
    _description = 'Course Review'
    _order = 'create_date desc'
    _rec_name = 'display_name'

    course_id = fields.Many2one(
        comodel_name='learnsphere.course',
        string='Course',
        required=True,
        ondelete='cascade',
    )
    user_id = fields.Many2one(
        comodel_name='res.users',
        string='Reviewer',
        required=True,
        default=lambda self: self.env.user,
    )
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True,
    )
    
    # Rating
    rating = fields.Selection(
        selection=[
            ('1', '1 Star'),
            ('2', '2 Stars'),
            ('3', '3 Stars'),
            ('4', '4 Stars'),
            ('5', '5 Stars'),
        ],
        string='Rating',
        required=True,
    )
    rating_value = fields.Integer(
        string='Rating Value',
        compute='_compute_rating_value',
        store=True,
    )
    
    # Review Content
    title = fields.Char(
        string='Review Title',
    )
    review_text = fields.Text(
        string='Review',
    )
    
    # Status
    is_verified = fields.Boolean(
        string='Verified Enrollment',
        compute='_compute_is_verified',
        store=True,
        help='User is/was enrolled in this course',
    )
    
    # Helpful tracking
    helpful_count = fields.Integer(
        string='Helpful Votes',
        default=0,
    )
    
    # Related fields
    instructor_id = fields.Many2one(
        related='course_id.instructor_id',
        string='Instructor',
        store=True,
    )
    user_image = fields.Binary(
        related='user_id.image_128',
        string='Reviewer Image',
    )

    @api.depends('user_id', 'course_id')
    def _compute_display_name(self):
        """Compute display name"""
        for review in self:
            if review.user_id and review.course_id:
                review.display_name = f"{review.user_id.name}'s review of {review.course_id.name}"
            else:
                review.display_name = "New Review"

    @api.depends('rating')
    def _compute_rating_value(self):
        """Convert rating selection to integer"""
        for review in self:
            review.rating_value = int(review.rating) if review.rating else 0

    @api.depends('user_id', 'course_id')
    def _compute_is_verified(self):
        """Check if user is enrolled in the course"""
        for review in self:
            enrolled = self.env['learnsphere.attendee'].search_count([
                ('user_id', '=', review.user_id.id),
                ('course_id', '=', review.course_id.id),
            ])
            review.is_verified = enrolled > 0

    @api.constrains('user_id', 'course_id')
    def _check_enrollment_and_progress(self):
        """Validate user can review the course"""
        for review in self:
            # Check if enrolled
            attendee = self.env['learnsphere.attendee'].search([
                ('user_id', '=', review.user_id.id),
                ('course_id', '=', review.course_id.id),
            ], limit=1)
            
            if not attendee:
                raise ValidationError(
                    _("You must be enrolled in the course to submit a review.")
                )
            
            # Check minimum progress (25%)
            progress = self.env['learnsphere.progress'].search([
                ('user_id', '=', review.user_id.id),
                ('course_id', '=', review.course_id.id),
            ], limit=1)
            
            if not progress or progress.completion_percentage < 25:
                raise ValidationError(
                    _("You must complete at least 25%% of the course to submit a review.")
                )

    @api.constrains('user_id', 'course_id')
    def _check_unique_review(self):
        """Ensure one review per user per course"""
        for review in self:
            existing = self.search([
                ('user_id', '=', review.user_id.id),
                ('course_id', '=', review.course_id.id),
                ('id', '!=', review.id),
            ])
            if existing:
                raise ValidationError(
                    _("You have already reviewed this course. You can edit your existing review.")
                )

    def action_mark_helpful(self):
        """Increment helpful count"""
        for review in self:
            review.helpful_count += 1

    _sql_constraints = [
        (
            'unique_user_course_review',
            'UNIQUE(user_id, course_id)',
            'Only one review per user per course is allowed!'
        ),
    ]
