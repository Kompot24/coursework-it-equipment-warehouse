from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Category, Component, BuildRequest, AssemblyItem, HandoverAct


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class ComponentSerializer(serializers.ModelSerializer):
    category_instance = CategorySerializer(read_only=True, source='category')
    user_instance = UserSerializer(read_only=True, source='user')

    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

    class Meta:
        model = Component
        fields = [
            'id', 'category', 'category_instance', 'model_name', 'serial_number',
            'specifications', 'quantity_stock', 'status', 'created_at',
            'picture', 'user', 'user_instance'
        ]


class BuildRequestSerializer(serializers.ModelSerializer):
    user_instance = UserSerializer(read_only=True, source='user')

    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

    class Meta:
        model = BuildRequest
        fields = [
            'id', 'employee', 'engineer', 'request_type', 'target_workload',
            'status', 'comment', 'created_at', 'user', 'user_instance'
        ]


class AssemblyItemSerializer(serializers.ModelSerializer):
    request_instance = BuildRequestSerializer(read_only=True, source='request')
    component_instance = ComponentSerializer(read_only=True, source='component')
    user_instance = UserSerializer(read_only=True, source='user')

    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

    class Meta:
        model = AssemblyItem
        fields = [
            'id', 'request', 'request_instance', 'component', 'component_instance',
            'quantity', 'installed_at', 'user', 'user_instance'
        ]


class HandoverActSerializer(serializers.ModelSerializer):
    request_instance = BuildRequestSerializer(read_only=True, source='request')
    user_instance = UserSerializer(read_only=True, source='user')

    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

    class Meta:
        model = HandoverAct
        fields = [
            'id', 'request', 'request_instance', 'receiver_user', 'issuer_user',
            'inventory_tag', 'workplace_location', 'signed_at', 'user', 'user_instance'
        ]