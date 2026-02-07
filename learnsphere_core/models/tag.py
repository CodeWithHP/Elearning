# -*- coding: utf-8 -*-

from odoo import models, fields


class LearnSphereTag(models.Model):
    """Course Tag Model for Flexible Categorization"""
    
    _name = 'learnsphere.tag'
    _description = 'Course Tag'
    _order = 'name'

    name = fields.Char(
        string='Tag Name',
        required=True,
        translate=True,
    )
    color = fields.Integer(
        string='Color Index',
        default=0,
    )
    active = fields.Boolean(
        string='Active',
        default=True,
    )

    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Tag name must be unique!'),
    ]
