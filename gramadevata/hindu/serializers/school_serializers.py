from rest_framework import serializers
from ..models import VillageSchool
from ..utils import image_path_to_binary  

class VillageSchoolSerializer(serializers.ModelSerializer):
    image_location = serializers.SerializerMethodField()

    class Meta:
        model = VillageSchool
        fields = '__all__'

    # def get_image_location(self, obj):
    #     images = obj.image_location or []
    #     return [image_path_to_binary(img) for img in images]

    
    def get_image_location(self, obj):

        images = obj.image_location or []

        # Handle string input like: '["market\\path\\img1.jpg", "market\\path\\img2.jpg"]'
        if isinstance(images, str):
            # Remove brackets if present
            images = images.strip().strip('[]')

            # Split on comma
            images = images.split(',')

        cleaned = []
        for img in images:
            # Remove quotes and whitespace, replace backslashes
            img = img.strip().strip('"').strip("'").replace('\\', '/')

            if not img or img == '/':
                continue

            try:
                cleaned.append(image_path_to_binary(img))
            except FileNotFoundError:
                continue
            except Exception:
                continue

        return cleaned

