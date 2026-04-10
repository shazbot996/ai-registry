from django.conf import settings

class DynamicSameSiteMiddleware:
    """
    Dynamically sets the SameSite attribute on session cookies based on the request origin.

    For same-origin requests (e.g., from the Django admin or browsable API),
    it allows the default 'Lax' setting to be used, which is more secure and
    avoids browser issues with non-HTTPS connections, fixing login loops.

    For cross-origin requests from the allowed frontend origins (e.g., React dev server),
    it sets SameSite='None' on the response cookie to allow it to be sent,
    enabling authenticated API calls from the frontend.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Determine if the request is cross-origin. A request is considered cross-origin
        # if the 'Origin' header is present and from an allowed origin, OR if the
        # 'Referer' header indicates it's coming from our frontend dev server.
        # The 'Referer' check is a fallback for proxies that might strip 'Origin'.
        origin = request.headers.get('Origin')
        referer = request.headers.get('Referer')

        is_cross_origin = False
        if origin and origin in settings.CORS_ALLOWED_ORIGINS:
            is_cross_origin = True
        elif referer and referer.startswith("http://localhost:3000"):
            is_cross_origin = True

        if is_cross_origin and not settings.IS_PRODUCTION:
            # For cross-origin requests, we must set SameSite='None' on both the
            # session and CSRF cookies to allow them to be sent from the frontend.
            if 'sessionid' in response.cookies:
                response.cookies['sessionid']['samesite'] = 'None'
            if 'csrftoken' in response.cookies:
                response.cookies['csrftoken']['samesite'] = 'None'

        return response