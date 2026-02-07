# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class AttendeeWizard(models.TransientModel):
    """Wizard for Adding Multiple Attendees to a Course"""
    
    _name = 'learnsphere.attendee.wizard'
    _description = 'Add Attendees Wizard'

    course_id = fields.Many2one(
        comodel_name='learnsphere.course',
        string='Course',
        required=True,
        default=lambda self: self.env.context.get('active_id'),
    )
    user_ids = fields.Many2many(
        comodel_name='res.users',
        relation='learnsphere_attendee_wizard_user_rel',
        column1='wizard_id',
        column2='user_id',
        string='Users to Add',
        required=True,
    )
    enrollment_type = fields.Selection(
        selection=[
            ('invited', 'Invited'),
            ('purchased', 'Purchased'),
        ],
        string='Enrollment Type',
        default='invited',
        required=True,
    )
    expiry_date = fields.Datetime(
        string='Access Expiry Date',
        help='Leave empty for unlimited access',
    )
    send_notification = fields.Boolean(
        string='Send Email Notification',
        default=True,
    )

    # Display info
    course_name = fields.Char(
        related='course_id.name',
        string='Course Name',
    )
    existing_attendee_count = fields.Integer(
        string='Current Attendees',
        compute='_compute_existing_count',
    )

    @api.depends('course_id')
    def _compute_existing_count(self):
        """Count existing attendees"""
        for wizard in self:
            wizard.existing_attendee_count = len(wizard.course_id.attendee_ids)

    @api.onchange('course_id')
    def _onchange_course_id(self):
        """Filter out already enrolled users"""
        if self.course_id:
            existing_user_ids = self.course_id.attendee_ids.mapped('user_id.id')
            return {
                'domain': {
                    'user_ids': [('id', 'not in', existing_user_ids)]
                }
            }

    def action_add_attendees(self):
        """Add selected users as course attendees"""
        self.ensure_one()
        
        if not self.user_ids:
            raise UserError(_("Please select at least one user to add."))
        
        added_count = 0
        skipped_users = []
        
        for user in self.user_ids:
            # Check if already enrolled
            existing = self.env['learnsphere.attendee'].search([
                ('course_id', '=', self.course_id.id),
                ('user_id', '=', user.id),
            ], limit=1)
            
            if existing:
                skipped_users.append(user.name)
                continue
            
            # Create attendee record
            self.env['learnsphere.attendee'].create({
                'course_id': self.course_id.id,
                'user_id': user.id,
                'enrollment_type': self.enrollment_type,
                'expiry_date': self.expiry_date,
                'state': 'active',
            })
            added_count += 1
            
            # Send notification if enabled
            if self.send_notification:
                self._send_enrollment_notification(user)
        
        # Return result message
        message = _("%s attendee(s) added successfully.") % added_count
        if skipped_users:
            message += _(" Skipped (already enrolled): %s") % ", ".join(skipped_users)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Attendees Added'),
                'message': message,
                'type': 'success' if added_count > 0 else 'warning',
                'sticky': False,
            }
        }

    def _send_enrollment_notification(self, user):
        """Send enrollment notification email to user
        
        Args:
            user: res.users record to notify
        """
        # TODO: Implement email notification
        # This would use Odoo's mail template system
        pass

    def action_cancel(self):
        """Cancel and close wizard"""
        return {'type': 'ir.actions.act_window_close'}
