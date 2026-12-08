from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from django.db.models import Avg, Count, Max, Min, Q
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, serializers, status, viewsets
from io import BytesIO
from django.http import HttpResponse
import openpyxl
from openpyxl.styles import Font, Alignment
import pyotp
from django.core.cache import cache
from rest_framework.permissions import BasePermission, IsAuthenticated

from itEquipmentWarehouse.models import Component, Category, BuildRequest, AssemblyItem, HandoverAct
from itEquipmentWarehouse.serializers import (
    ComponentSerializer,
    CategorySerializer,
    BuildRequestSerializer,
    AssemblyItemSerializer,
    HandoverActSerializer,
)

from itEquipmentWarehouse.models import (
    AssemblyItem,
    BuildRequest,
    Category,
    Component,
    HandoverAct,
    UserProfile,
)

class OTPRequiredForWrite(BasePermission):
    message = "Для редактирования требуется 2FA."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        return bool(cache.get(f"otp_good_{request.user.id}", False))

class UserProfileViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]

    class OTPSerializer(serializers.Serializer):
        key = serializers.CharField()

    @action(detail=False, url_path="otp-login", methods=["POST"], serializer_class=OTPSerializer)
    def otp_login(self, request, *args, **kwargs):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        totp = pyotp.TOTP(profile.otp_key)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        success = False
        if totp.now() == serializer.validated_data["key"].strip():
            cache.set(f"otp_good_{request.user.id}", True, 60)
            success = True

        return Response(
            {"success": success},
            status=status.HTTP_200_OK if success else status.HTTP_400_BAD_REQUEST,
        )

    @action(detail=False, url_path="otp-status", methods=["GET"])
    def get_otp_status(self, request, *args, **kwargs):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        otp_good = bool(cache.get(f"otp_good_{request.user.id}", False))
        return Response({
            "otp_good": otp_good,
            "otp_key": profile.otp_key,
        })

def build_excel_response(filename, headers, rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Данные"

    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    for row in rows:
        ws.append(row)

    for column_cells in ws.columns:
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        ws.column_dimensions[column_cells[0].column_letter].width = min(max_length + 4, 50)

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response

@method_decorator(ensure_csrf_cookie, name='dispatch')
class UserInfoView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        if not request.user.is_authenticated:
            return Response({
                'is_authenticated': False,
                'is_superuser': False,
                'username': '',
                'users': []
            })

        users_list = []
        if request.user.is_superuser:
            users_list = list(User.objects.values('id', 'username'))

        return Response({
            'is_authenticated': True,
            'is_superuser': request.user.is_superuser,
            'id': request.user.id,
            'username': request.user.username,
            'users': users_list
        })


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return Response({'detail': 'Успешный вход'})
        return Response(
            {'detail': 'Неверный логин или пароль'},
            status=status.HTTP_400_BAD_REQUEST
        )


class LogoutView(APIView):
    def post(self, request):
        if request.user.is_authenticated:
            cache.delete(f"otp_good_{request.user.id}")
        logout(request)
        return Response({'detail': 'Выход выполнен'})


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated, OTPRequiredForWrite]

    @action(detail=False, methods=["GET"], url_path="export")
    def export_excel(self, request, *args, **kwargs):
        qs = self.get_queryset()
        headers = ["ID", "Название", "Тип"]
        rows = [
            [
                item.id,
                item.name,
                "Самостоятельное устройство" if item.is_standalone else "Комплектующее",
            ]
            for item in qs
        ]
        return build_excel_response("categories.xlsx", headers, rows)

    def get_queryset(self):
        qs = super().get_queryset()

        item_id = self.request.query_params.get('id')
        if item_id and item_id.isdigit():
            qs = qs.filter(id=item_id)

        name = self.request.query_params.get('name')
        if name:
            qs = qs.filter(name__icontains=name)

        is_standalone = self.request.query_params.get('is_standalone')
        if is_standalone == 'true':
            qs = qs.filter(is_standalone=True)
        elif is_standalone == 'false':
            qs = qs.filter(is_standalone=False)

        has_picture = self.request.query_params.get('has_picture')
        if has_picture == 'true':
            qs = qs.exclude(picture='').exclude(picture__isnull=True)
        elif has_picture == 'false':
            qs = qs.filter(Q(picture='') | Q(picture__isnull=True))

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ComponentViewSet(viewsets.ModelViewSet):
    queryset = Component.objects.select_related('category').all()
    serializer_class = ComponentSerializer
    permission_classes = [IsAuthenticated, OTPRequiredForWrite]

    @action(detail=False, methods=["GET"], url_path="export")
    def export_excel(self, request, *args, **kwargs):
        qs = self.get_queryset()
        headers = [
            "ID",
            "Модель",
            "Серийный номер",
            "Технические характеристики",
            "Кол-во на складе",
            "Статус",
            "Категория",
            "Пользователь",
        ]
        rows = [
            [
                item.id,
                item.model_name,
                item.serial_number,
                item.specifications,
                item.quantity_stock,
                item.status,
                item.category.name if item.category else "",
                item.user.username if item.user else "",
            ]
            for item in qs
        ]
        return build_excel_response("components.xlsx", headers, rows)

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id and user_id.isdigit():
                qs = qs.filter(user_id=user_id)

        item_id = self.request.query_params.get('id')
        if item_id and item_id.isdigit():
            qs = qs.filter(id=item_id)

        model_name = self.request.query_params.get('model_name')
        if model_name:
            qs = qs.filter(model_name__icontains=model_name)

        serial_number = self.request.query_params.get('serial_number')
        if serial_number:
            qs = qs.filter(serial_number__icontains=serial_number)

        specifications = self.request.query_params.get('specifications')
        if specifications:
            qs = qs.filter(specifications__icontains=specifications)

        quantity_stock = self.request.query_params.get('quantity_stock')
        if quantity_stock and quantity_stock.isdigit():
            qs = qs.filter(quantity_stock=quantity_stock)

        status = self.request.query_params.get('status')
        if status:
            qs = qs.filter(status__iexact=status)

        category_id = self.request.query_params.get('category')
        if category_id and category_id.isdigit():
            qs = qs.filter(category_id=category_id)

        has_picture = self.request.query_params.get('has_picture')
        if has_picture == 'true':
            qs = qs.exclude(picture='').exclude(picture__isnull=True)
        elif has_picture == 'false':
            qs = qs.filter(Q(picture='') | Q(picture__isnull=True))

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("quantity_stock"),
            max=Max("quantity_stock"),
            min=Min("quantity_stock"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class BuildRequestViewSet(viewsets.ModelViewSet):
    queryset = BuildRequest.objects.select_related('employee', 'engineer').prefetch_related('items').all()
    serializer_class = BuildRequestSerializer
    permission_classes = [IsAuthenticated, OTPRequiredForWrite]

    @action(detail=False, methods=["GET"], url_path="export")
    def export_excel(self, request, *args, **kwargs):
        qs = self.get_queryset()
        type_map = {"assembly": "Сборка", "upgrade": "Апгрейд"}
        status_map = {
            "pending": "Ожидает",
            "in_progress": "В сборке",
            "completed": "Готово",
            "cancelled": "Отменено",
        }
        headers = ["ID", "Назначение", "ID сотрудника", "Тип", "Статус", "Комментарий", "Пользователь"]
        rows = [
            [
                item.id,
                item.target_workload,
                item.employee_id,
                type_map.get(item.request_type, item.request_type),
                status_map.get(item.status, item.status),
                item.comment,
                item.user.username if item.user else "",
            ]
            for item in qs
        ]
        return build_excel_response("build_requests.xlsx", headers, rows)

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id and user_id.isdigit():
                qs = qs.filter(user_id=user_id)

        item_id = self.request.query_params.get('id')
        if item_id and item_id.isdigit():
            qs = qs.filter(id=item_id)

        target_workload = self.request.query_params.get('target_workload')
        if target_workload:
            qs = qs.filter(target_workload__icontains=target_workload)

        employee_id = self.request.query_params.get('employee')
        if employee_id and employee_id.isdigit():
            qs = qs.filter(employee_id=employee_id)

        request_type = self.request.query_params.get('request_type')
        if request_type:
            qs = qs.filter(request_type=request_type)

        status = self.request.query_params.get('status')
        if status:
            qs = qs.filter(status=status)

        comment = self.request.query_params.get('comment')
        if comment:
            qs = qs.filter(comment__icontains=comment)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class AssemblyItemViewSet(viewsets.ModelViewSet):
    queryset = AssemblyItem.objects.select_related('request', 'component').all()
    serializer_class = AssemblyItemSerializer
    permission_classes = [IsAuthenticated, OTPRequiredForWrite]

    @action(detail=False, methods=["GET"], url_path="export")
    def export_excel(self, request, *args, **kwargs):
        qs = self.get_queryset()
        headers = ["ID", "Заявка", "Компонент", "Количество", "Пользователь"]
        rows = [
            [
                item.id,
                f"Заявка #{item.request_id} ({item.request.target_workload})" if item.request else item.request_id,
                item.component.model_name if item.component else item.component_id,
                item.quantity,
                item.user.username if item.user else "",
            ]
            for item in qs
        ]
        return build_excel_response("assembly_items.xlsx", headers, rows)

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id and user_id.isdigit():
                qs = qs.filter(user_id=user_id)

        item_id = self.request.query_params.get('id')
        if item_id and item_id.isdigit():
            qs = qs.filter(id=item_id)

        request_id = self.request.query_params.get('request')
        if request_id and request_id.isdigit():
            qs = qs.filter(request_id=request_id)

        component_id = self.request.query_params.get('component')
        if component_id and component_id.isdigit():
            qs = qs.filter(component_id=component_id)

        quantity = self.request.query_params.get('quantity')
        if quantity and quantity.isdigit():
            qs = qs.filter(quantity=quantity)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("quantity"),
            max=Max("quantity"),
            min=Min("quantity"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class HandoverActViewSet(viewsets.ModelViewSet):
    queryset = HandoverAct.objects.select_related('request', 'receiver_user', 'issuer_user').all()
    serializer_class = HandoverActSerializer
    permission_classes = [IsAuthenticated, OTPRequiredForWrite]

    @action(detail=False, methods=["GET"], url_path="export")
    def export_excel(self, request, *args, **kwargs):
        qs = self.get_queryset()
        headers = ["ID", "Инв. номер", "Кабинет", "Заявка", "ID получателя", "ID инженера", "Пользователь"]
        rows = [
            [
                item.id,
                item.inventory_tag,
                item.workplace_location,
                f"Заявка #{item.request_id}" if item.request_id else "",
                item.receiver_user_id,
                item.issuer_user_id,
                item.user.username if item.user else "",
            ]
            for item in qs
        ]
        return build_excel_response("handover_acts.xlsx", headers, rows)

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id and user_id.isdigit():
                qs = qs.filter(user_id=user_id)

        item_id = self.request.query_params.get('id')
        if item_id and item_id.isdigit():
            qs = qs.filter(id=item_id)

        inventory_tag = self.request.query_params.get('inventory_tag')
        if inventory_tag:
            qs = qs.filter(inventory_tag__icontains=inventory_tag)

        workplace_location = self.request.query_params.get('workplace_location')
        if workplace_location:
            qs = qs.filter(workplace_location__icontains=workplace_location)

        request_id = self.request.query_params.get('request')
        if request_id and request_id.isdigit():
            qs = qs.filter(request_id=request_id)

        receiver_user = self.request.query_params.get('receiver_user')
        if receiver_user and receiver_user.isdigit():
            qs = qs.filter(receiver_user_id=receiver_user)

        issuer_user = self.request.query_params.get('issuer_user')
        if issuer_user and issuer_user.isdigit():
            qs = qs.filter(issuer_user_id=issuer_user)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField(allow_null=True)
        max = serializers.IntegerField(allow_null=True)
        min = serializers.IntegerField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)