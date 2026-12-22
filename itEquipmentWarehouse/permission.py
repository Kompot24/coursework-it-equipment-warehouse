import datetime
from rest_framework import permissions
from rest_framework.permissions import BasePermission


class OTPRequiredForWrite(BasePermission):
    message = "Для редактирования данных требуется подтверждение 2FA."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        totp_timeout = request.session.get("totp_timeout")
        if not totp_timeout or totp_timeout < datetime.datetime.now().timestamp():
            return False

        return bool(request.session.get("totp_activated", False))