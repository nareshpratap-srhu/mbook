import time
from django.conf import settings
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.utils.cache import add_never_cache_headers


class SessionIdleTimeoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            current_time = int(time.time())
            last_activity = request.session.get("last_activity", current_time)

            if current_time - last_activity > settings.SESSION_COOKIE_AGE:
                logout(request)
                return redirect('user:login')

            request.session["last_activity"] = current_time

        response = self.get_response(request)
        return response


class GlobalNoCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        add_never_cache_headers(response)
        return response
