"""Authenticated, owner-scoped FCM device registration endpoint."""
from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import PushDevice


def valid_token(value):
    return (isinstance(value, str) and 20 <= len(value) <= 2048
            and not any(ch.isspace() for ch in value))


@api_view(['POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def push_device(request):
    token = request.data.get('fcm_token')
    if not valid_token(token):
        return Response({'detail': 'A valid FCM registration token is required.'},
                        status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        PushDevice.objects.filter(user=request.user, token=token).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    # A single Firebase installation can belong to only one Django account.
    # The last authenticated registration owns it; never expose token in response.
    with transaction.atomic():
        _, created = PushDevice.objects.update_or_create(
            token=token, defaults={'user': request.user}
        )
    return Response({'registered': True},
                    status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
