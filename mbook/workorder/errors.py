from django.http import JsonResponse
import logging

logger = logging.getLogger(__name__)

class WorkOrderAlreadyExists(Exception):
    pass


def json_error_response(message="Something went wrong",status=400,error=None):
    if error:
        logger.exception(error)
    return JsonResponse(
        {
            "success": False,
            "message": message
        },
        status=status
    )


class WorkOrderItemError(Exception):
    pass