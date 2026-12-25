"""توحيد استجابات REST API ومعالجة الأخطاء باللغة العربية."""
from rest_framework.response import Response
from rest_framework.views import exception_handler
from rest_framework import status


def api_success(data=None, message="تمت العملية بنجاح", http_status=status.HTTP_200_OK):
    """إرجاع استجابة نجاح موحدة."""
    return Response(
        {
            "success": True,
            "message": message,
            "data": data if data is not None else {},
        },
        status=http_status,
    )


def api_error(message="تعذر تنفيذ العملية", errors=None, http_status=status.HTTP_400_BAD_REQUEST):
    """إرجاع استجابة خطأ موحدة."""
    return Response(
        {
            "success": False,
            "message": message,
            "errors": errors if errors is not None else {},
        },
        status=http_status,
    )


def custom_exception_handler(exc, context):
    """تحويل أخطاء DRF إلى الصيغة الموحدة للمشروع."""
    response = exception_handler(exc, context)
    if response is not None:
        return Response(
            {
                "success": False,
                "message": "تعذر تنفيذ العملية",
                "errors": response.data,
            },
            status=response.status_code,
        )
    return response
