/**
 * LearnSphere Core JavaScript
 */

odoo.define('learnsphere_core.main', function (require) {
    'use strict';

    const publicWidget = require('web.public.widget');
    const ajax = require('web.ajax');

    /**
     * Course Enrollment Handler
     */
    publicWidget.registry.LearnSphereCourse = publicWidget.Widget.extend({
        selector: '.o_learnsphere_course_detail',
        events: {
            'click .o_enroll_btn': '_onEnrollClick',
        },

        _onEnrollClick: function (ev) {
            const $btn = $(ev.currentTarget);
            $btn.addClass('loading').prop('disabled', true);
        },
    });

    /**
     * Lesson Player Handler
     */
    publicWidget.registry.LearnSphereLesson = publicWidget.Widget.extend({
        selector: '.o_learnsphere_lesson_player',
        events: {
            'click #btn_complete': '_onCompleteClick',
        },

        _onCompleteClick: function (ev) {
            const $btn = $(ev.currentTarget);
            const lessonId = $btn.data('lesson-id');
            
            $btn.addClass('loading').prop('disabled', true);

            ajax.jsonRpc('/lesson/' + lessonId + '/complete', 'call', {})
                .then(function (result) {
                    if (result && result.success) {
                        // Update UI
                        $btn.removeClass('loading btn-success')
                            .addClass('btn-outline-success')
                            .html('<i class="fa fa-check me-2"/> Completed');
                        
                        // Show success message
                        if (result.points_earned > 0) {
                            LearnSphere.showNotification(
                                'Lesson completed! +' + result.points_earned + ' points',
                                'success'
                            );
                        }
                        
                        // Refresh after delay
                        setTimeout(function () {
                            location.reload();
                        }, 1000);
                    }
                })
                .catch(function (error) {
                    $btn.removeClass('loading').prop('disabled', false);
                    LearnSphere.showNotification('Error completing lesson', 'error');
                });
        },
    });

    /**
     * Quiz Handler
     */
    publicWidget.registry.LearnSphereQuiz = publicWidget.Widget.extend({
        selector: '.o_learnsphere_quiz',
        events: {
            'click #btn_next': '_onNextClick',
            'change input[name="option"]': '_onOptionChange',
        },

        start: function () {
            this._super.apply(this, arguments);
            this._startTimer();
        },

        _startTimer: function () {
            const $timer = this.$('#quiz_timer');
            if ($timer.length && $timer.data('time-limit')) {
                const timeLimit = parseInt($timer.data('time-limit')) * 60; // in seconds
                const startTime = parseInt($timer.data('start-time'));
                const now = Math.floor(Date.now() / 1000);
                let remaining = timeLimit - (now - startTime);

                const updateTimer = () => {
                    if (remaining <= 0) {
                        // Auto-submit quiz
                        this.$('#quiz_form').submit();
                        return;
                    }
                    
                    const minutes = Math.floor(remaining / 60);
                    const seconds = remaining % 60;
                    $timer.text(
                        String(minutes).padStart(2, '0') + ':' + 
                        String(seconds).padStart(2, '0')
                    );
                    
                    if (remaining <= 60) {
                        $timer.addClass('text-danger');
                    }
                    
                    remaining--;
                };

                updateTimer();
                setInterval(updateTimer, 1000);
            }
        },

        _onOptionChange: function (ev) {
            const $option = $(ev.currentTarget);
            const $label = $option.closest('label');
            
            // Visual feedback
            this.$('.list-group-item').removeClass('border-primary');
            if ($option.is(':checked')) {
                $label.addClass('border-primary');
            }
        },

        _onNextClick: function (ev) {
            const $btn = $(ev.currentTarget);
            const attemptId = $btn.data('attempt-id');
            const questionId = $btn.data('question-id');
            const nextIndex = $btn.data('next-index');
            
            // Get selected options
            const selectedOptions = [];
            this.$('input[name="option"]:checked').each(function () {
                selectedOptions.push(parseInt($(this).val()));
            });

            $btn.addClass('loading').prop('disabled', true);

            // Save answer
            ajax.jsonRpc('/quiz/attempt/' + attemptId + '/answer', 'call', {
                question_id: questionId,
                selected_options: selectedOptions
            }).then(function () {
                // Navigate to next question
                window.location.href = '/quiz/attempt/' + attemptId + '?question_index=' + nextIndex;
            }).catch(function () {
                $btn.removeClass('loading').prop('disabled', false);
                LearnSphere.showNotification('Error saving answer', 'error');
            });
        },
    });

    /**
     * Review Form Handler
     */
    publicWidget.registry.LearnSphereReview = publicWidget.Widget.extend({
        selector: '.o_learnsphere_review_form',
        events: {
            'click .rating-star': '_onStarClick',
            'submit form': '_onSubmit',
        },

        _onStarClick: function (ev) {
            const rating = $(ev.currentTarget).data('rating');
            this.$('input[name="rating"]').val(rating);
            
            // Update visual stars
            this.$('.rating-star').each(function () {
                const starRating = $(this).data('rating');
                $(this).removeClass('fa-star fa-star-o')
                    .addClass(starRating <= rating ? 'fa-star' : 'fa-star-o');
            });
        },

        _onSubmit: function (ev) {
            const $form = $(ev.currentTarget);
            const rating = $form.find('input[name="rating"]').val();
            
            if (!rating || rating < 1) {
                ev.preventDefault();
                LearnSphere.showNotification('Please select a rating', 'warning');
                return false;
            }
        },
    });

    /**
     * Global LearnSphere utilities
     */
    window.LearnSphere = {
        /**
         * Show notification toast
         */
        showNotification: function (message, type) {
            type = type || 'info';
            const bgClass = {
                'success': 'bg-success',
                'error': 'bg-danger',
                'warning': 'bg-warning',
                'info': 'bg-info'
            }[type] || 'bg-info';

            const $toast = $(`
                <div class="toast align-items-center text-white ${bgClass} border-0" 
                     role="alert" aria-live="assertive" aria-atomic="true">
                    <div class="d-flex">
                        <div class="toast-body">${message}</div>
                        <button type="button" class="btn-close btn-close-white me-2 m-auto" 
                                data-bs-dismiss="toast"></button>
                    </div>
                </div>
            `);

            let $container = $('#learnsphere-toast-container');
            if (!$container.length) {
                $container = $('<div id="learnsphere-toast-container" class="toast-container position-fixed top-0 end-0 p-3"></div>');
                $('body').append($container);
            }

            $container.append($toast);
            const toast = new bootstrap.Toast($toast[0], { delay: 3000 });
            toast.show();

            $toast.on('hidden.bs.toast', function () {
                $(this).remove();
            });
        },

        /**
         * Confirm dialog
         */
        confirm: function (message, callback) {
            if (confirm(message)) {
                callback();
            }
        },

        /**
         * Format duration
         */
        formatDuration: function (minutes) {
            if (minutes < 60) {
                return minutes + ' min';
            }
            const hours = Math.floor(minutes / 60);
            const mins = minutes % 60;
            return hours + 'h ' + (mins > 0 ? mins + 'm' : '');
        },

        /**
         * Update progress bar
         */
        updateProgress: function ($progress, percentage) {
            const $bar = $progress.find('.progress-bar');
            $bar.css('width', percentage + '%')
                .attr('aria-valuenow', percentage)
                .text(Math.round(percentage) + '%');
        }
    };

    // Initialize on page load
    $(document).ready(function () {
        // Enable Bootstrap tooltips
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });

        // Smooth scroll for anchor links
        $('a[href^="#"]').on('click', function (e) {
            const target = $(this.getAttribute('href'));
            if (target.length) {
                e.preventDefault();
                $('html, body').animate({
                    scrollTop: target.offset().top - 100
                }, 500);
            }
        });
    });

    return {
        LearnSphereLesson: publicWidget.registry.LearnSphereLesson,
        LearnSphereCourse: publicWidget.registry.LearnSphereCourse,
        LearnSphereQuiz: publicWidget.registry.LearnSphereQuiz,
        LearnSphereReview: publicWidget.registry.LearnSphereReview,
    };
});
