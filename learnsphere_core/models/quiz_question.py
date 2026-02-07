# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LearnSphereQuizQuestion(models.Model):
    """Quiz Question Model"""
    
    _name = 'learnsphere.quiz.question'
    _description = 'Quiz Question'
    _order = 'sequence, id'

    quiz_id = fields.Many2one(
        comodel_name='learnsphere.quiz',
        string='Quiz',
        required=True,
        ondelete='cascade',
    )
    sequence = fields.Integer(
        string='Sequence',
        default=10,
    )
    question_text = fields.Text(
        string='Question',
        required=True,
        translate=True,
    )
    question_type = fields.Selection(
        selection=[
            ('single', 'Single Choice'),
            ('multiple', 'Multiple Choice'),
        ],
        string='Question Type',
        required=True,
        default='single',
    )
    option_ids = fields.One2many(
        comodel_name='learnsphere.quiz.option',
        inverse_name='question_id',
        string='Options',
    )
    points = fields.Integer(
        string='Points',
        default=10,
        help='Points awarded for correct answer',
    )
    explanation = fields.Text(
        string='Explanation',
        translate=True,
        help='Explanation shown after answering',
    )
    image = fields.Binary(
        string='Question Image',
        attachment=True,
        help='Optional image for the question',
    )

    # Related fields
    course_id = fields.Many2one(
        related='quiz_id.course_id',
        string='Course',
        store=True,
    )

    @api.constrains('option_ids')
    def _check_options(self):
        """Validate question has at least 2 options and at least one correct"""
        for question in self:
            if len(question.option_ids) < 2:
                raise ValidationError(
                    _("Question '%s' must have at least 2 options.") % question.question_text[:50]
                )
            
            correct_options = question.option_ids.filtered(lambda o: o.is_correct)
            if not correct_options:
                raise ValidationError(
                    _("Question '%s' must have at least one correct option.") % question.question_text[:50]
                )
            
            if question.question_type == 'single' and len(correct_options) > 1:
                raise ValidationError(
                    _("Single choice question '%s' can only have one correct option.") % question.question_text[:50]
                )

    def get_correct_options(self):
        """Get list of correct option IDs"""
        self.ensure_one()
        return self.option_ids.filtered(lambda o: o.is_correct).ids

    def check_answer(self, selected_option_ids):
        """Check if selected options are correct
        
        Args:
            selected_option_ids: List of selected option IDs
            
        Returns:
            Boolean indicating if answer is correct
        """
        self.ensure_one()
        correct_ids = set(self.get_correct_options())
        selected_ids = set(selected_option_ids) if selected_option_ids else set()
        
        if self.question_type == 'single':
            # For single choice, exactly one correct option must be selected
            return correct_ids == selected_ids
        else:
            # For multiple choice, all correct options must be selected
            return correct_ids == selected_ids
