from rest_framework import serializers
from ..models import TourGuide

class TourGuideSerializer(serializers.ModelSerializer):
    class Meta:
        model = TourGuide
        fields = '__all__'
