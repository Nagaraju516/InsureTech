import logging
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def safe_exception_handler(exc, context):
    """Wrap DRF exception handler so unhandled errors never leak internals."""
    response = exception_handler(exc, context)
    if response is not None:
        return response

    logger.exception('Unhandled API exception', exc_info=exc)
    return Response(
        {'detail': 'An unexpected internal error occurred. Please try again later.'},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
