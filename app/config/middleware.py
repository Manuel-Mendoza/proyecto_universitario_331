from django.shortcuts import redirect


RUTAS_PUBLICAS = ('/login/', '/api/health/', '/admin/', '/static/', '/__reload__/')


class SesionDemoMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.session.get('sesion_demo') and not request.path.startswith(RUTAS_PUBLICAS):
            return redirect('login')
        return self.get_response(request)
