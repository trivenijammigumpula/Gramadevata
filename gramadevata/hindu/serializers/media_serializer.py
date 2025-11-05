# from rest_framework import serializers
# from ..models import Media
# from django.utils.timesince import timesince



# class MediaSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Media
#         fields = "__all__"

#     def get_posted_time_ago(self,obj):
#         return f"{timesince(obj.created_at)} ago"







from rest_framework import serializers
from ..models import Media
from django.conf import settings

class MediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = "__all__"

