# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LearnSphereLesson(models.Model):
    """Lesson Model for Course Content"""
    
    _name = 'learnsphere.lesson'
    _description = 'Course Lesson'
    _order = 'sequence, id'

    name = fields.Char(
        string='Lesson Title',
        required=True,
        translate=True,
    )
    sequence = fields.Integer(
        string='Sequence',
        default=10,
    )
    course_id = fields.Many2one(
        comodel_name='learnsphere.course',
        string='Course',
        required=True,
        ondelete='cascade',
    )
    description = fields.Text(
        string='Description',
        translate=True,
    )
    
    # Lesson Type
    lesson_type = fields.Selection(
        selection=[
            ('video', 'Video'),
            ('document', 'Document'),
            ('image', 'Image'),
            ('quiz', 'Quiz'),
        ],
        string='Lesson Type',
        required=True,
        default='video',
    )
    
    # Duration
    duration = fields.Float(
        string='Duration (Minutes)',
        help='Estimated lesson duration in minutes',
    )

    # Video Content Fields
    video_url = fields.Char(
        string='Video URL',
        help='External video URL (YouTube, Vimeo, etc.)',
    )
    video_file = fields.Binary(
        string='Video File',
        attachment=True,
    )
    video_filename = fields.Char(
        string='Video Filename',
    )
    video_source = fields.Selection(
        selection=[
            ('url', 'External URL'),
            ('file', 'Upload File'),
        ],
        string='Video Source',
        default='url',
    )

    # Document Content Fields
    document_file = fields.Binary(
        string='Document File',
        attachment=True,
    )
    document_filename = fields.Char(
        string='Document Filename',
    )
    document_type = fields.Selection(
        selection=[
            ('pdf', 'PDF'),
            ('doc', 'Word Document'),
            ('ppt', 'PowerPoint'),
            ('other', 'Other'),
        ],
        string='Document Type',
    )

    # Image Content Fields
    image_file = fields.Binary(
        string='Image',
        attachment=True,
    )
    image_filename = fields.Char(
        string='Image Filename',
    )

    # Quiz Content Fields
    quiz_id = fields.Many2one(
        comodel_name='learnsphere.quiz',
        string='Quiz',
        ondelete='set null',
    )

    # Access Control
    is_preview = fields.Boolean(
        string='Preview Lesson',
        default=False,
        help='Allow non-enrolled users to preview this lesson',
    )
    allow_download = fields.Boolean(
        string='Allow Download',
        default=False,
        help='Allow learners to download document content',
    )
    is_mandatory = fields.Boolean(
        string='Mandatory',
        default=True,
        help='Required for course completion',
    )

    # Related fields
    course_state = fields.Selection(
        related='course_id.state',
        string='Course State',
        store=True,
    )
    instructor_id = fields.Many2one(
        related='course_id.instructor_id',
        string='Instructor',
        store=True,
    )

    # Active
    active = fields.Boolean(
        string='Active',
        default=True,
    )

    @api.onchange('lesson_type')
    def _onchange_lesson_type(self):
        """Clear content fields when lesson type changes"""
        self.video_url = False
        self.video_file = False
        self.document_file = False
        self.image_file = False
        self.quiz_id = False

    @api.constrains('lesson_type', 'video_url', 'video_file', 'document_file', 'image_file', 'quiz_id')
    def _check_content(self):
        """Validate lesson has appropriate content for its type"""
        for lesson in self:
            if lesson.lesson_type == 'video':
                if lesson.video_source == 'url' and not lesson.video_url:
                    raise ValidationError(_("Video lessons with URL source must have a video URL."))
                elif lesson.video_source == 'file' and not lesson.video_file:
                    raise ValidationError(_("Video lessons with file source must have a video file."))
            elif lesson.lesson_type == 'document':
                if not lesson.document_file:
                    raise ValidationError(_("Document lessons must have a document file."))
            elif lesson.lesson_type == 'image':
                if not lesson.image_file:
                    raise ValidationError(_("Image lessons must have an image file."))
            # Quiz can be empty during creation, validated on course publish

    def get_video_embed_url(self):
        """Convert video URL to embed format"""
        self.ensure_one()
        if not self.video_url:
            return False
        
        url = self.video_url
        
        # YouTube conversion
        if 'youtube.com/watch' in url:
            video_id = url.split('v=')[1].split('&')[0] if 'v=' in url else ''
            return f'https://www.youtube.com/embed/{video_id}'
        elif 'youtu.be/' in url:
            video_id = url.split('youtu.be/')[1].split('?')[0]
            return f'https://www.youtube.com/embed/{video_id}'
        
        # Vimeo conversion
        elif 'vimeo.com/' in url:
            video_id = url.split('vimeo.com/')[1].split('?')[0]
            return f'https://player.vimeo.com/video/{video_id}'
        
        # Return original if not recognized
        return url

    def get_next_lesson(self):
        """Get the next lesson in sequence"""
        self.ensure_one()
        next_lesson = self.env['learnsphere.lesson'].search([
            ('course_id', '=', self.course_id.id),
            ('sequence', '>', self.sequence),
        ], order='sequence', limit=1)
        return next_lesson

    def get_previous_lesson(self):
        """Get the previous lesson in sequence"""
        self.ensure_one()
        prev_lesson = self.env['learnsphere.lesson'].search([
            ('course_id', '=', self.course_id.id),
            ('sequence', '<', self.sequence),
        ], order='sequence desc', limit=1)
        return prev_lesson
