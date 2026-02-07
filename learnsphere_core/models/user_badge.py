# -*- coding: utf-8 -*-

from odoo import models, fields, api


class LearnSphereUserBadge(models.Model):
    """User Badge Model for Awarded Badges"""
    
    _name = 'learnsphere.user.badge'
    _description = 'User Badge'
    _order = 'earned_date desc'
    _rec_name = 'display_name'

    user_id = fields.Many2one(
        comodel_name='res.users',
        string='User',
        required=True,
        ondelete='cascade',
    )
    badge_id = fields.Many2one(
        comodel_name='learnsphere.badge',
        string='Badge',
        required=True,
        ondelete='cascade',
    )
    display_name = fields.Char(
        string='Display Name',
        compute='_compute_display_name',
        store=True,
    )
    earned_date = fields.Datetime(
        string='Earned Date',
        default=fields.Datetime.now,
        readonly=True,
    )
    course_id = fields.Many2one(
        comodel_name='learnsphere.course',
        string='Related Course',
        help='Course related to earning this badge (if applicable)',
    )
    
    # Related fields for display
    badge_name = fields.Char(
        related='badge_id.name',
        string='Badge Name',
    )
    badge_image = fields.Binary(
        related='badge_id.image',
        string='Badge Image',
    )
    badge_description = fields.Text(
        related='badge_id.description',
        string='Badge Description',
    )

    @api.depends('user_id', 'badge_id')
    def _compute_display_name(self):
        """Compute display name"""
        for record in self:
            if record.user_id and record.badge_id:
                record.display_name = f"{record.user_id.name} - {record.badge_id.name}"
            else:
                record.display_name = "User Badge"

    _sql_constraints = [
        (
            'unique_user_badge_unique',
            'UNIQUE(user_id, badge_id)',
            'User can only earn a unique badge once!'
        ),
    ]
