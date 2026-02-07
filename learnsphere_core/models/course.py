# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime


class LearnSphereCourse(models.Model):
    """Main Course Model for LearnSphere Platform"""
    
    _name = 'learnsphere.course'
    _description = 'Course'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sequence, name'

    # Basic Information
    name = fields.Char(
        string='Course Title',
        required=True,
        tracking=True,
        translate=True,
    )
    code = fields.Char(
        string='Course Code',
        readonly=True,
        copy=False,
        default='New',
    )
    description = fields.Html(
        string='Description',
        translate=True,
        sanitize_style=True,
    )
    short_description = fields.Text(
        string='Short Description',
        translate=True,
        help='Brief description for course catalog',
    )
    image = fields.Binary(
        string='Course Image',
        attachment=True,
    )
    sequence = fields.Integer(
        string='Sequence',
        default=10,
    )

    # Relationships
    instructor_id = fields.Many2one(
        comodel_name='res.users',
        string='Instructor',
        required=True,
        default=lambda self: self.env.user,
        tracking=True,
    )
    category_id = fields.Many2one(
        comodel_name='learnsphere.category',
        string='Category',
        tracking=True,
    )
    tag_ids = fields.Many2many(
        comodel_name='learnsphere.tag',
        relation='learnsphere_course_tag_rel',
        column1='course_id',
        column2='tag_id',
        string='Tags',
    )
    lesson_ids = fields.One2many(
        comodel_name='learnsphere.lesson',
        inverse_name='course_id',
        string='Lessons',
    )
    attendee_ids = fields.One2many(
        comodel_name='learnsphere.attendee',
        inverse_name='course_id',
        string='Attendees',
    )
    review_ids = fields.One2many(
        comodel_name='learnsphere.review',
        inverse_name='course_id',
        string='Reviews',
    )
    progress_ids = fields.One2many(
        comodel_name='learnsphere.progress',
        inverse_name='course_id',
        string='Progress Records',
    )

    # Course Details
    duration = fields.Float(
        string='Duration (Hours)',
        help='Estimated course duration in hours',
    )
    difficulty_level = fields.Selection(
        selection=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
        ],
        string='Difficulty Level',
        default='beginner',
        tracking=True,
    )
    prerequisites = fields.Text(
        string='Prerequisites',
        translate=True,
    )
    learning_outcomes = fields.Text(
        string='Learning Outcomes',
        translate=True,
    )

    # Visibility & Access Control
    visibility = fields.Selection(
        selection=[
            ('public', 'Public'),
            ('members', 'Members Only'),
            ('enrolled', 'Enrolled Only'),
        ],
        string='Visibility',
        default='public',
        required=True,
        tracking=True,
        help='Public: Visible to everyone\n'
             'Members Only: Visible to logged-in users\n'
             'Enrolled Only: Visible only to enrolled users',
    )
    access_type = fields.Selection(
        selection=[
            ('free', 'Free'),
            ('paid', 'Paid'),
        ],
        string='Access Type',
        default='free',
        required=True,
        tracking=True,
    )
    price = fields.Float(
        string='Price',
        default=0.0,
        tracking=True,
    )
    currency_id = fields.Many2one(
        comodel_name='res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
    )

    # Publishing State
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('published', 'Published'),
            ('archived', 'Archived'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True,
    )
    is_published = fields.Boolean(
        string='Is Published',
        compute='_compute_is_published',
        store=True,
    )
    publish_date = fields.Datetime(
        string='Publish Date',
        readonly=True,
    )

    # Computed Statistics
    lesson_count = fields.Integer(
        string='Lesson Count',
        compute='_compute_lesson_count',
        store=True,
    )
    total_enrollments = fields.Integer(
        string='Total Enrollments',
        compute='_compute_enrollment_stats',
        store=True,
    )
    average_rating = fields.Float(
        string='Average Rating',
        compute='_compute_review_stats',
        store=True,
        digits=(2, 1),
    )
    review_count = fields.Integer(
        string='Review Count',
        compute='_compute_review_stats',
        store=True,
    )
    completion_rate = fields.Float(
        string='Completion Rate (%)',
        compute='_compute_completion_rate',
        store=True,
    )

    # Active flag
    active = fields.Boolean(
        string='Active',
        default=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Generate course code on creation"""
        for vals in vals_list:
            if vals.get('code', 'New') == 'New':
                vals['code'] = self.env['ir.sequence'].next_by_code('learnsphere.course') or 'New'
        return super().create(vals_list)

    @api.depends('state')
    def _compute_is_published(self):
        """Compute is_published based on state"""
        for course in self:
            course.is_published = course.state == 'published'

    @api.depends('lesson_ids')
    def _compute_lesson_count(self):
        """Compute total lesson count"""
        for course in self:
            course.lesson_count = len(course.lesson_ids)

    @api.depends('attendee_ids', 'attendee_ids.state')
    def _compute_enrollment_stats(self):
        """Compute enrollment statistics"""
        for course in self:
            course.total_enrollments = len(
                course.attendee_ids.filtered(lambda a: a.state == 'active')
            )

    @api.depends('review_ids', 'review_ids.rating')
    def _compute_review_stats(self):
        """Compute review statistics"""
        for course in self:
            reviews = course.review_ids
            course.review_count = len(reviews)
            if reviews:
                course.average_rating = sum(r.rating for r in reviews) / len(reviews)
            else:
                course.average_rating = 0.0

    @api.depends('progress_ids', 'progress_ids.state')
    def _compute_completion_rate(self):
        """Compute course completion rate"""
        for course in self:
            total_progress = len(course.progress_ids)
            if total_progress:
                completed = len(course.progress_ids.filtered(lambda p: p.state == 'completed'))
                course.completion_rate = (completed / total_progress) * 100
            else:
                course.completion_rate = 0.0

    def action_publish(self):
        """Publish the course"""
        for course in self:
            # Validate course has at least one lesson
            if not course.lesson_ids:
                raise ValidationError(_("Cannot publish a course without lessons."))
            
            # Validate all quiz lessons have valid quizzes
            quiz_lessons = course.lesson_ids.filtered(lambda l: l.lesson_type == 'quiz')
            for lesson in quiz_lessons:
                if not lesson.quiz_id or not lesson.quiz_id.question_ids:
                    raise ValidationError(
                        _("Quiz lesson '%s' must have a valid quiz with questions.") % lesson.name
                    )
            
            course.write({
                'state': 'published',
                'publish_date': datetime.now(),
            })
        return True

    def action_unpublish(self):
        """Unpublish the course (set to draft)"""
        self.write({'state': 'draft'})
        return True

    def action_archive(self):
        """Archive the course"""
        self.write({'state': 'archived'})
        return True

    def action_unarchive(self):
        """Restore archived course to draft"""
        self.write({'state': 'draft'})
        return True

    def action_view_attendees(self):
        """Open attendee list for this course"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Attendees'),
            'res_model': 'learnsphere.attendee',
            'view_mode': 'tree,form',
            'domain': [('course_id', '=', self.id)],
            'context': {'default_course_id': self.id},
        }

    def action_add_attendees(self):
        """Open attendee wizard"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Add Attendees'),
            'res_model': 'learnsphere.attendee.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_course_id': self.id},
        }

    def action_view_progress(self):
        """View learner progress for this course"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Learner Progress'),
            'res_model': 'learnsphere.progress',
            'view_mode': 'tree,form',
            'domain': [('course_id', '=', self.id)],
            'context': {'default_course_id': self.id},
        }

    @api.constrains('price', 'access_type')
    def _check_price(self):
        """Validate price for paid courses"""
        for course in self:
            if course.access_type == 'paid' and course.price <= 0:
                raise ValidationError(_("Paid courses must have a price greater than 0."))

    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Course code must be unique!'),
    ]
