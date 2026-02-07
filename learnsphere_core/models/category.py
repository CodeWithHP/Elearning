# -*- coding: utf-8 -*-

from odoo import models, fields, api


class LearnSphereCategory(models.Model):
    """Course Category Model with Hierarchical Structure"""
    
    _name = 'learnsphere.category'
    _description = 'Course Category'
    _order = 'sequence, name'
    _parent_name = 'parent_id'
    _parent_store = True
    _rec_name = 'complete_name'

    name = fields.Char(
        string='Category Name',
        required=True,
        translate=True,
    )
    complete_name = fields.Char(
        string='Complete Name',
        compute='_compute_complete_name',
        recursive=True,
        store=True,
    )
    parent_id = fields.Many2one(
        comodel_name='learnsphere.category',
        string='Parent Category',
        index=True,
        ondelete='cascade',
    )
    parent_path = fields.Char(
        index=True,
        unaccent=False,
    )
    child_ids = fields.One2many(
        comodel_name='learnsphere.category',
        inverse_name='parent_id',
        string='Subcategories',
    )
    sequence = fields.Integer(
        string='Sequence',
        default=10,
    )
    image = fields.Binary(
        string='Category Image',
        attachment=True,
    )
    description = fields.Text(
        string='Description',
        translate=True,
    )
    course_count = fields.Integer(
        string='Course Count',
        compute='_compute_course_count',
    )
    active = fields.Boolean(
        string='Active',
        default=True,
    )

    @api.depends('name', 'parent_id.complete_name')
    def _compute_complete_name(self):
        """Compute complete hierarchical name"""
        for category in self:
            if category.parent_id:
                category.complete_name = f"{category.parent_id.complete_name} / {category.name}"
            else:
                category.complete_name = category.name

    def _compute_course_count(self):
        """Compute number of courses in this category"""
        for category in self:
            category.course_count = self.env['learnsphere.course'].search_count([
                ('category_id', '=', category.id)
            ])

    @api.constrains('parent_id')
    def _check_parent_id(self):
        """Prevent circular category hierarchy"""
        if not self._check_recursion():
            raise ValueError("Error! You cannot create recursive categories.")

    def name_get(self):
        """Display complete hierarchical name"""
        result = []
        for record in self:
            result.append((record.id, record.complete_name or record.name))
        return result
