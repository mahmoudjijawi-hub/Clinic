"""وسيط تتبع المستخدم والعيادة الحالية لكل طلب HTTP."""
import threading

_request_context = threading.local()


def get_current_user():
    """إرجاع المستخدم الحالي المرتبط بالطلب النشط."""
    return getattr(_request_context, "user", None)


def get_current_clinic():
    """إرجاع العيادة الحالية المرتبطة بالمستخدم المسجل دخوله فقط."""
    return getattr(_request_context, "clinic", None)


class CurrentRequestContextMiddleware:
    """
    يحدد المستخدم والعيادة الحالية من الحساب المسجل دخوله فقط
    لمنع أي تلاعب بمعرف العيادة من جهة المستخدم.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            _request_context.user = user
            _request_context.clinic = getattr(user, "clinic", None)
            request.current_clinic = _request_context.clinic
        else:
            _request_context.user = None
            _request_context.clinic = None
            request.current_clinic = None

        try:
            response = self.get_response(request)
        finally:
            _request_context.user = None
            _request_context.clinic = None

        return response
