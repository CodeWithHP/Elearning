# -*- coding: utf-8 -*-

from odoo import models, fields


class LearnSphereQuizOption(models.Model):
    """Quiz Option/Answer Choice Model"""
    
    _name = 'learnsphere.quiz.option'
    _description = 'Quiz Option'
    _order = 'sequence, id'

    question_id = fields.Many2one(
        comodel_name='learnsphere.quiz.question',
        string='Question',
        required=True,
        ondelete='cascade',
    )
    sequence = fields.Integer(
        string='Sequence',
        default=10,
    )
    option_text = fields.Char(
        string='Option Text',
        required=True,
        translate=True,
    )
    is_correct = fields.Boolean(
        string='Correct Answer',
        default=False,
    )
    
    # Related fields
    quiz_id = fields.Many2one(
        related='question_id.quiz_id',
        string='Quiz',
        store=True,
    )
