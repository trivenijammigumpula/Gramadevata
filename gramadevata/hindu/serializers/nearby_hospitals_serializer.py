from rest_framework import serializers
from ..models import NearbyHospital
from ..utils import image_path_to_binary

class NearbyHospitalSerializer(serializers.ModelSerializer):
    image_location = serializers.SerializerMethodField()
    license_copy=serializers.SerializerMethodField()

    class Meta:
        model = NearbyHospital
        fields = "__all__"

    def get_image_location(self, instance):
        filename = instance.image_location
        
        if isinstance(filename, list):
            image_paths = filename
        elif isinstance(filename, str):
            # Remove square brackets, double quotes, and single quotes, then split by comma
            image_paths = filename.strip('[]').replace('"', '').replace("'", '').split(',')
            image_paths = [path.strip() for path in image_paths]  # Clean up any extra spaces
        else:
            image_paths = []

        return [image_path_to_binary(path) for path in image_paths]




    def get_license_copy(self, instance):
        filename = instance.license_copy
        
        if isinstance(filename, list):
            image_paths = filename
        elif isinstance(filename, str):
            # Remove square brackets, double quotes, and single quotes, then split by comma
            image_paths = filename.strip('[]').replace('"', '').replace("'", '').split(',')
            image_paths = [path.strip() for path in image_paths]  # Clean up any extra spaces
        else:
            image_paths = []

        return [image_path_to_binary(path) for path in image_paths]
    
    # def get_image_location(self, instance):
    #     filename = instance.image_location
        
    #     if isinstance(filename, list):
    #         image_paths = filename
    #     elif isinstance(filename, str):
    #         image_paths = filename.strip('[]').replace('"', '').split(',')
    #         image_paths = [path.strip() for path in image_paths]  # Clean up any extra spaces
    #     else:
    #         image_paths = []

    #     return [image_path_to_binary(path) for path in image_paths]







class NearbyHospitalSerializer1(serializers.ModelSerializer):
    image_location = serializers.SerializerMethodField()

    class Meta:
        model = NearbyHospital
        fields = ["_id","name","image_location","map_location","address"]

    def get_image_location(self, instance):
        filename = instance.image_location
        
        if isinstance(filename, list):
            image_paths = filename
        elif isinstance(filename, str):
            # Remove square brackets, double quotes, and single quotes, then split by comma
            image_paths = filename.strip('[]').replace('"', '').replace("'", '').split(',')
            image_paths = [path.strip() for path in image_paths]  # Clean up any extra spaces
        else:
            image_paths = []

        return [image_path_to_binary(path) for path in image_paths]