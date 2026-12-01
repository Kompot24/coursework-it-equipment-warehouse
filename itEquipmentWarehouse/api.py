from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from django.db.models import Avg, Count, Max, Min

from itEquipmentWarehouse.models import Component, Category, BuildRequest, AssemblyItem, HandoverAct
from itEquipmentWarehouse.serializers import (
    ComponentSerializer,
    CategorySerializer,
    BuildRequestSerializer,
    AssemblyItemSerializer,
    HandoverActSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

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

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user_id=user_id)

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

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user_id=user_id)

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

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user_id=user_id)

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

    def get_queryset(self):
        qs = super().get_queryset()

        if not self.request.user.is_authenticated:
            return qs.none()

        if not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id:
                qs = qs.filter(user_id=user_id)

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