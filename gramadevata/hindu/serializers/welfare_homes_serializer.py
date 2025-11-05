from rest_framework import serializers
from ..models import WelfareHomes
from ..utils import image_path_to_binary

class WelfareHomesSerializer(serializers.ModelSerializer):
    image_location = serializers.SerializerMethodField()

    def get_image_location(self, instance):
        filename = instance.image_location

        if not filename:
            return []

        if isinstance(filename, list):
            image_paths = filename
        elif isinstance(filename, str):
            # Fix for stringified list like '["path\\to\\file.jpg"]'
            filename = filename.strip('[]').replace('"', '').replace("'", '')
            image_paths = [path.strip() for path in filename.split(',') if path.strip()]
        else:
            image_paths = []

        return [image_path_to_binary(path) for path in image_paths]

    class Meta:
        model = WelfareHomes
        fields = "__all__"




class WelfareHomesSerializer1(serializers.ModelSerializer):
    image_location = serializers.SerializerMethodField()

    def get_image_location(self, instance):
        filename = instance.image_location

        if not filename:
            return []

        if isinstance(filename, list):
            image_paths = filename
        elif isinstance(filename, str):
            # Fix for stringified list like '["path\\to\\file.jpg"]'
            filename = filename.strip('[]').replace('"', '').replace("'", '')
            image_paths = [path.strip() for path in filename.split(',') if path.strip()]
        else:
            image_paths = []

        return [image_path_to_binary(path) for path in image_paths]

    class Meta:
        model = WelfareHomes
        fields =["_id","name","image_location"]








class WelfareHomesSerializer2(serializers.ModelSerializer):


    class Meta:
        model = WelfareHomes
        fields = "__all__"
