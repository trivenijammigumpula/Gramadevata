from rest_framework import serializers
from ..models import TourOperator

class TourOperatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = TourOperator
        fields = '__all__'




