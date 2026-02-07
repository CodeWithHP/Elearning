# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime


class LearnSphereAttendee(models.Model):
    """Course Attendee/Enrollment Model"""
    
    _name = 'learnsphere.attendee'
    _description = 'Course Attendee'
    _order = 'enrollment_date desc'
    _rec_name = 'display_name'

    course_id = fields.Many2one(
        comodel_name='learnsphere.course',
        string='Course',
        required=True,
        ondelete='cascade',
    )
    user_id = fields.Many2one(
        comodel_name='res.users',
        string='Learner',
        required=True,
        ondelete='cascade',
    )
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True,
    )
    
    # Enrollment Details
    enrollment_type = fields.Selection(
        selection=[
            ('self', 'Self Enrollment'),
            ('invited', 'Invited'),
            ('purchased', 'Purchased'),
        ],
        string='Enrollment Type',
        default='self',
        required=True,
    )
    enrollment_date = fields.Datetime(
        string='Enrollment Date',
        default=fields.Datetime.now,
        readonly=True,
    )
    expiry_date = fields.Datetime(
        string='Expiry Date',
        help='Leave empty for unlimited access',
    )
    
    # State
    state = fields.Selection(
        selection=[
            ('active', 'Active'),
            ('expired', 'Expired'),
            ('suspended', 'Suspended'),
        ],
        string='Status',
        default='active',
        required=True,
    )
    
    # Related fields
    instructor_id = fields.Many2one(
        related='course_id.instructor_id',
        string='Instructor',
        store=True,
    )
    course_state = fields.Selection(
        related='course_id.state',
        string='Course Status',
    )

    # Progress reference
    progress_id = fields.Many2one(
        comodel_name='learnsphere.progress',
        string='Progress',
        compute='_compute_progress_id',
    )
    completion_percentage = fields.Float(
        string='Progress (%)',
        compute='_compute_progress_id',
    )

    @api.depends('user_id', 'course_id')
    def _compute_display_name(self):
        """Compute display name as User - Course"""
        for attendee in self:
            if attendee.user_id and attendee.course_id:
                attendee.display_name = f"{attendee.user_id.name} - {attendee.course_id.name}"
            else:
                attendee.display_name = "New Attendee"

    def _compute_progress_id(self):
        """Get associated progress record"""
        for attendee in self:
            progress = self.env['learnsphere.progress'].search([
                ('user_id', '=', attendee.user_id.id),
                ('course_id', '=', attendee.course_id.id),
            ], limit=1)
            attendee.progress_id = progress.id if progress else False
            attendee.completion_percentage = progress.completion_percentage if progress else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        """Create progress record when attendee is created"""
        attendees = super().create(vals_list)
        
        for attendee in attendees:
            # Create progress record if doesn't exist
            existing_progress = self.env['learnsphere.progress'].search([
                ('user_id', '=', attendee.user_id.id),
                ('course_id', '=', attendee.course_id.id),
            ], limit=1)
            
            if not existing_progress:
                self.env['learnsphere.progress'].create({
                    'user_id': attendee.user_id.id,
                    'course_id': attendee.course_id.id,
                    'state': 'enrolled',
                })
        
        return attendees

    def action_suspend(self):
        """Suspend attendee access"""
        self.write({'state': 'suspended'})

    def action_activate(self):
        """Reactivate suspended attendee"""
        self.write({'state': 'active'})

    def check_expiry(self):
        """Check and update expired enrollments (scheduled action)"""
        expired = self.search([
            ('state', '=', 'active'),
            ('expiry_date', '!=', False),
            ('expiry_date', '<', datetime.now()),
        ])
        expired.write({'state': 'expired'})
        return True

    @api.constrains('user_id', 'course_id')
    def _check_unique_enrollment(self):
        """Ensure unique enrollment per user per course"""
        for attendee in self:
            existing = self.search([
                ('user_id', '=', attendee.user_id.id),
                ('course_id', '=', attendee.course_id.id),
                ('id', '!=', attendee.id),
            ])
            if existing:
                raise ValidationError(
                    _("User '%s' is already enrolled in course '%s'.") % (
                        attendee.user_id.name,
                        attendee.course_id.name
                    )
                )

    _sql_constraints = [
        (
            'unique_user_course',
            'UNIQUE(user_id, course_id)',
            'A user can only be enrolled once per course!'
        ),
    ]
