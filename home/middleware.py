from urllib.parse import urlencode

from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse


class NotFoundRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if response.status_code != 404 or request.method not in ('GET', 'HEAD'):
            return response

        not_found_url = reverse('page_not_found')
        static_prefix = (
            settings.STATIC_URL
            if settings.STATIC_URL.startswith('/')
            else f'/{settings.STATIC_URL}'
        )

        if (
            request.path == not_found_url
            or request.path == '/favicon.ico'
            or request.path.startswith(static_prefix)
        ):
            return response

        query = urlencode({'path': request.path})
        return redirect(f'{not_found_url}?{query}')
