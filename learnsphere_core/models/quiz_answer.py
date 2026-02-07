# -*- coding: utf-8 -*-

from odoo import models, fields, api


class LearnSphereQuizAnswer(models.Model):
    """Quiz Answer Model for Individual Question Responses"""
    
    _name = 'learnsphere.quiz.answer'
    _description = 'Quiz Answer'
    _order = 'id'

    attempt_id = fields.Many2one(
        comodel_name='learnsphere.quiz.attempt',
        string='Attempt',
        required=True,
        ondelete='cascade',
    )
    question_id = fields.Many2one(
        comodel_name='learnsphere.quiz.question',
        string='Question',
        required=True,
    )
    selected_option_ids = fields.Many2many(
        comodel_name='learnsphere.quiz.option',
        relation='learnsphere_answer_option_rel',
        column1='answer_id',
        column2='option_id',
        string='Selected Options',
    )
    is_correct = fields.Boolean(
        string='Is Correct',
        compute='_compute_is_correct',
        store=True,
    )

    # Related fields
    quiz_id = fields.Many2one(
        related='attempt_id.quiz_id',
        string='Quiz',
        store=True,
    )
    user_id = fields.Many2one(
        related='attempt_id.user_id',
        string='User',
        store=True,
    )

    @api.depends('selected_option_ids', 'question_id')
    def _compute_is_correct(self):
        """Check if answer is correct"""
        for answer in self:
            if answer.question_id and answer.selected_option_ids:
                answer.is_correct = answer.question_id.check_answer(
                    answer.selected_option_ids.ids
                )
            else:
                answer.is_correct = False

    _sql_constraints = [
        (
            'unique_question_per_attempt',
            'UNIQUE(attempt_id, question_id)',
            'Only one answer per question per attempt is allowed!'
        ),
    ]
