from django.utils import timezone
from django.conf import settings
from rest_framework.exceptions import Throttled, PermissionDenied, APIException
from assistant.models import UserAIUsage, GlobalAIUsage

class ServiceUnavailable(APIException):
    status_code = 503
    default_detail = 'AI service is temporarily unavailable due to high usage.'
    default_code = 'service_unavailable'

def check_ai_limits(user):
    """
    Validates per-user and global AI usage limits.
    Raises REST framework exceptions if limits are exceeded.
    Returns: dictionary with remaining user requests and max allowance.
    """
    now = timezone.now()
    today = now.date()
    
    # Configuration
    max_user_daily = getattr(settings, 'AI_MAX_REQUESTS_PER_USER_DAY', 20)
    min_seconds = getattr(settings, 'AI_MIN_SECONDS_BETWEEN_REQUESTS', 5)
    global_limit = getattr(settings, 'AI_GLOBAL_DAILY_LIMIT', 1500)
    global_warning = getattr(settings, 'AI_GLOBAL_WARNING_THRESHOLD', 0.90)

    # 1. Global Limit Check
    global_usage, _ = GlobalAIUsage.objects.get_or_create(pk=1)
    
    # Reset Global if it's a new day
    if global_usage.last_reset_date != today:
        global_usage.total_requests_today = 0
        global_usage.last_reset_date = today
        global_usage.save()
        
    global_threshold = int(global_limit * global_warning)
    if global_usage.total_requests_today >= global_threshold:
        raise ServiceUnavailable("AI service is temporarily unavailable due to high usage.")

    # 2. User Setup and Reset Logic
    user_usage, _ = UserAIUsage.objects.get_or_create(user=user)
    
    if user_usage.last_reset_date != today:
        user_usage.daily_count = 0
        user_usage.last_reset_date = today
        # Don't save yet, we save on success

    # 3. Rate Limit Check (5 seconds)
    # Only check rate limit if they've made a request today
    if user_usage.daily_count > 0:
        time_since_last = (now - user_usage.last_request_time).total_seconds()
        if time_since_last < min_seconds:
            wait_time = int(min_seconds - time_since_last)
            # Raise standard DRF Throttled exception (HTTP 429)
            raise Throttled(detail=f"You are sending requests too fast. Try again in {wait_time} seconds.")

    # 4. Daily Limit Check
    if user_usage.daily_count >= max_user_daily:
        raise PermissionDenied("You have reached your daily AI usage limit.")

    # --- SUCCESS PATH ---
    # Update User Usage
    user_usage.daily_count += 1
    user_usage.last_request_time = now
    user_usage.save()
    
    # Update Global Usage
    global_usage.total_requests_today += 1
    global_usage.save()

    remaining_requests = max_user_daily - user_usage.daily_count

    return {
        "allowed": True,
        "remaining_requests": remaining_requests,
        "max_requests": max_user_daily
    }
