# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from odoo.exceptions import AccessError
import json


class LearnSphereWebsite(http.Controller):
    """Main Website Controller for LearnSphere Learner Portal"""

    # ==========================================
    # Course Catalog
    # ==========================================
    
    @http.route('/courses', type='http', auth='public', website=True)
    def course_catalog(self, category=None, search=None, page=1, **kwargs):
        """Display course catalog with filtering"""
        domain = [('state', '=', 'published')]
        
        # Visibility filtering
        if request.env.user._is_public():
            domain.append(('visibility', '=', 'public'))
        else:
            domain.append(('visibility', 'in', ['public', 'members']))
        
        # Category filter
        if category:
            domain.append(('category_id', '=', int(category)))
        
        # Search filter
        if search:
            domain.extend(['|', '|',
                ('name', 'ilike', search),
                ('short_description', 'ilike', search),
                ('tag_ids.name', 'ilike', search),
            ])
        
        # Pagination
        page = int(page)
        per_page = 12
        offset = (page - 1) * per_page
        
        Course = request.env['learnsphere.course'].sudo()
        total_courses = Course.search_count(domain)
        courses = Course.search(domain, limit=per_page, offset=offset, order='sequence, name')
        
        # Categories for filter
        categories = request.env['learnsphere.category'].sudo().search([])
        
        # Pagination info
        total_pages = (total_courses + per_page - 1) // per_page
        
        values = {
            'courses': courses,
            'categories': categories,
            'current_category': int(category) if category else None,
            'search': search or '',
            'page': page,
            'total_pages': total_pages,
            'total_courses': total_courses,
        }
        
        return request.render('learnsphere_core.course_catalog', values)

    @http.route('/courses/<int:course_id>', type='http', auth='public', website=True)
    def course_detail(self, course_id, **kwargs):
        """Display course detail page"""
        course = request.env['learnsphere.course'].sudo().browse(course_id)
        
        if not course.exists() or course.state != 'published':
            return request.not_found()
        
        # Check visibility
        if request.env.user._is_public() and course.visibility != 'public':
            return request.redirect('/web/login?redirect=/courses/%s' % course_id)
        
        # Check if user is enrolled
        is_enrolled = False
        progress = None
        if not request.env.user._is_public():
            attendee = request.env['learnsphere.attendee'].sudo().search([
                ('course_id', '=', course_id),
                ('user_id', '=', request.env.user.id),
                ('state', '=', 'active'),
            ], limit=1)
            is_enrolled = bool(attendee)
            
            if is_enrolled:
                progress = request.env['learnsphere.progress'].sudo().search([
                    ('course_id', '=', course_id),
                    ('user_id', '=', request.env.user.id),
                ], limit=1)
        
        values = {
            'course': course,
            'is_enrolled': is_enrolled,
            'progress': progress,
            'reviews': course.review_ids[:5],  # Latest 5 reviews
        }
        
        return request.render('learnsphere_core.course_detail', values)

    @http.route('/courses/<int:course_id>/enroll', type='http', auth='user', website=True, methods=['POST'])
    def course_enroll(self, course_id, **kwargs):
        """Enroll current user in a course"""
        course = request.env['learnsphere.course'].sudo().browse(course_id)
        
        if not course.exists() or course.state != 'published':
            return request.not_found()
        
        # Check if already enrolled
        existing = request.env['learnsphere.attendee'].sudo().search([
            ('course_id', '=', course_id),
            ('user_id', '=', request.env.user.id),
        ], limit=1)
        
        if not existing:
            # Check access type
            if course.access_type == 'free':
                request.env['learnsphere.attendee'].sudo().create({
                    'course_id': course_id,
                    'user_id': request.env.user.id,
                    'enrollment_type': 'self',
                    'state': 'active',
                })
            else:
                # For paid courses, redirect to payment
                return request.redirect('/courses/%s?error=payment_required' % course_id)
        
        return request.redirect('/courses/%s' % course_id)

    # ==========================================
    # Lesson Player
    # ==========================================
    
    @http.route('/lesson/<int:lesson_id>', type='http', auth='user', website=True)
    def lesson_player(self, lesson_id, **kwargs):
        """Display lesson player"""
        lesson = request.env['learnsphere.lesson'].sudo().browse(lesson_id)
        
        if not lesson.exists():
            return request.not_found()
        
        course = lesson.course_id
        
        # Check enrollment (unless preview)
        if not lesson.is_preview:
            attendee = request.env['learnsphere.attendee'].sudo().search([
                ('course_id', '=', course.id),
                ('user_id', '=', request.env.user.id),
                ('state', '=', 'active'),
            ], limit=1)
            
            if not attendee:
                return request.redirect('/courses/%s?error=not_enrolled' % course.id)
        
        # Get progress
        progress = request.env['learnsphere.progress'].sudo().get_user_progress(
            request.env.user.id, course.id
        )
        progress.update_last_accessed()
        
        # Get navigation
        prev_lesson = lesson.get_previous_lesson()
        next_lesson = lesson.get_next_lesson()
        
        values = {
            'lesson': lesson,
            'course': course,
            'progress': progress,
            'prev_lesson': prev_lesson,
            'next_lesson': next_lesson,
            'is_completed': lesson.id in progress.completed_lesson_ids.ids,
        }
        
        if lesson.lesson_type == 'video':
            values['video_embed_url'] = lesson.get_video_embed_url()
        
        return request.render('learnsphere_core.lesson_player', values)

    @http.route('/lesson/<int:lesson_id>/complete', type='json', auth='user')
    def lesson_complete(self, lesson_id, **kwargs):
        """Mark lesson as completed"""
        lesson = request.env['learnsphere.lesson'].sudo().browse(lesson_id)
        
        if not lesson.exists():
            return {'success': False, 'error': 'Lesson not found'}
        
        progress = request.env['learnsphere.progress'].sudo().get_user_progress(
            request.env.user.id, lesson.course_id.id
        )
        
        progress.complete_lesson(lesson_id)
        
        return {
            'success': True,
            'completion_percentage': progress.completion_percentage,
            'is_course_completed': progress.state == 'completed',
        }

    # ==========================================
    # Quiz Interface
    # ==========================================
    
    @http.route('/quiz/<int:quiz_id>/start', type='http', auth='user', website=True)
    def quiz_start(self, quiz_id, **kwargs):
        """Start a new quiz attempt"""
        quiz = request.env['learnsphere.quiz'].sudo().browse(quiz_id)
        
        if not quiz.exists():
            return request.not_found()
        
        # Check enrollment
        attendee = request.env['learnsphere.attendee'].sudo().search([
            ('course_id', '=', quiz.course_id.id),
            ('user_id', '=', request.env.user.id),
            ('state', '=', 'active'),
        ], limit=1)
        
        if not attendee:
            return request.redirect('/courses/%s?error=not_enrolled' % quiz.course_id.id)
        
        # Check if can attempt
        if not quiz.can_user_attempt(request.env.user.id):
            return request.redirect('/courses/%s?error=max_attempts' % quiz.course_id.id)
        
        # Create new attempt
        attempt = request.env['learnsphere.quiz.attempt'].sudo().create({
            'quiz_id': quiz_id,
            'user_id': request.env.user.id,
        })
        
        return request.redirect('/quiz/attempt/%s' % attempt.id)

    @http.route('/quiz/attempt/<int:attempt_id>', type='http', auth='user', website=True)
    def quiz_attempt(self, attempt_id, question_index=0, **kwargs):
        """Display quiz question"""
        attempt = request.env['learnsphere.quiz.attempt'].sudo().browse(attempt_id)
        
        if not attempt.exists() or attempt.user_id.id != request.env.user.id:
            return request.not_found()
        
        if attempt.state != 'in_progress':
            return request.redirect('/quiz/attempt/%s/result' % attempt_id)
        
        quiz = attempt.quiz_id
        questions = quiz.question_ids.sorted('sequence')
        
        question_index = int(question_index)
        if question_index >= len(questions):
            question_index = len(questions) - 1
        
        current_question = questions[question_index] if questions else None
        
        # Get existing answer if any
        existing_answer = request.env['learnsphere.quiz.answer'].sudo().search([
            ('attempt_id', '=', attempt_id),
            ('question_id', '=', current_question.id if current_question else 0),
        ], limit=1)
        
        values = {
            'attempt': attempt,
            'quiz': quiz,
            'questions': questions,
            'current_question': current_question,
            'question_index': question_index,
            'total_questions': len(questions),
            'existing_answer': existing_answer,
        }
        
        return request.render('learnsphere_core.quiz_interface', values)

    @http.route('/quiz/attempt/<int:attempt_id>/answer', type='json', auth='user')
    def quiz_answer(self, attempt_id, question_id, selected_options, **kwargs):
        """Submit answer for a question"""
        attempt = request.env['learnsphere.quiz.attempt'].sudo().browse(attempt_id)
        
        if not attempt.exists() or attempt.user_id.id != request.env.user.id:
            return {'success': False, 'error': 'Invalid attempt'}
        
        if attempt.state != 'in_progress':
            return {'success': False, 'error': 'Attempt already completed'}
        
        # Create or update answer
        QuizAnswer = request.env['learnsphere.quiz.answer'].sudo()
        existing = QuizAnswer.search([
            ('attempt_id', '=', attempt_id),
            ('question_id', '=', question_id),
        ], limit=1)
        
        option_ids = [(6, 0, selected_options)]
        
        if existing:
            existing.write({'selected_option_ids': option_ids})
        else:
            QuizAnswer.create({
                'attempt_id': attempt_id,
                'question_id': question_id,
                'selected_option_ids': option_ids,
            })
        
        return {'success': True}

    @http.route('/quiz/attempt/<int:attempt_id>/submit', type='http', auth='user', website=True, methods=['POST'])
    def quiz_submit(self, attempt_id, **kwargs):
        """Submit quiz attempt"""
        attempt = request.env['learnsphere.quiz.attempt'].sudo().browse(attempt_id)
        
        if not attempt.exists() or attempt.user_id.id != request.env.user.id:
            return request.not_found()
        
        if attempt.state == 'in_progress':
            attempt.submit_attempt()
        
        return request.redirect('/quiz/attempt/%s/result' % attempt_id)

    @http.route('/quiz/attempt/<int:attempt_id>/result', type='http', auth='user', website=True)
    def quiz_result(self, attempt_id, **kwargs):
        """Display quiz result"""
        attempt = request.env['learnsphere.quiz.attempt'].sudo().browse(attempt_id)
        
        if not attempt.exists() or attempt.user_id.id != request.env.user.id:
            return request.not_found()
        
        values = {
            'attempt': attempt,
            'quiz': attempt.quiz_id,
            'course': attempt.course_id,
        }
        
        return request.render('learnsphere_core.quiz_result', values)

    # ==========================================
    # Learner Dashboard
    # ==========================================
    
    @http.route('/my/courses', type='http', auth='user', website=True)
    def my_courses(self, **kwargs):
        """Display learner's enrolled courses"""
        progress_records = request.env['learnsphere.progress'].sudo().search([
            ('user_id', '=', request.env.user.id),
        ])
        
        # Separate by status
        in_progress = progress_records.filtered(lambda p: p.state == 'in_progress')
        completed = progress_records.filtered(lambda p: p.state == 'completed')
        enrolled = progress_records.filtered(lambda p: p.state == 'enrolled')
        
        values = {
            'in_progress': in_progress,
            'completed': completed,
            'enrolled': enrolled,
            'total_courses': len(progress_records),
        }
        
        return request.render('learnsphere_core.my_courses', values)

    @http.route('/my/profile', type='http', auth='user', website=True)
    def my_profile(self, **kwargs):
        """Display learner profile with points and badges"""
        user = request.env.user
        dashboard_data = user.get_learner_dashboard_data()
        
        values = {
            'user': user,
            'dashboard': dashboard_data,
        }
        
        return request.render('learnsphere_core.learner_profile', values)

    # ==========================================
    # Reviews
    # ==========================================
    
    @http.route('/courses/<int:course_id>/review', type='http', auth='user', website=True, methods=['POST'])
    def submit_review(self, course_id, rating, title=None, review_text=None, **kwargs):
        """Submit a course review"""
        course = request.env['learnsphere.course'].sudo().browse(course_id)
        
        if not course.exists():
            return request.not_found()
        
        # Check if user can review
        existing_review = request.env['learnsphere.review'].sudo().search([
            ('course_id', '=', course_id),
            ('user_id', '=', request.env.user.id),
        ], limit=1)
        
        try:
            if existing_review:
                existing_review.write({
                    'rating': rating,
                    'title': title,
                    'review_text': review_text,
                })
            else:
                request.env['learnsphere.review'].sudo().create({
                    'course_id': course_id,
                    'user_id': request.env.user.id,
                    'rating': rating,
                    'title': title,
                    'review_text': review_text,
                })
        except Exception as e:
            return request.redirect('/courses/%s?error=%s' % (course_id, str(e)))
        
        return request.redirect('/courses/%s?success=review_submitted' % course_id)
