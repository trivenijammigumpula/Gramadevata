from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.conf import settings
from django.db.models import Q

from ..models import AddVillageDetails, Register
from ..serializers import AddVillageDetailsSerializer
from ..utils import save_image_to_azure, save_video_to_azure, send_mail



class AddVillageDetailsView(viewsets.ModelViewSet):
    queryset = AddVillageDetails.objects.all()
    serializer_class = AddVillageDetailsSerializer
    permission_classes = [IsAuthenticated] 

    def list(self, request):
        queryset = self.get_queryset().filter(status='ACTIVE')
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = AddVillageDetailsSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = AddVillageDetailsSerializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        try:
            instance = self.get_object()
            if instance.status != 'ACTIVE':
                return Response({"message": "This village detail is not active."}, status=status.HTTP_400_BAD_REQUEST)
            serializer = AddVillageDetailsSerializer(instance)
            return Response(serializer.data)
        
        except AddVillageDetails.DoesNotExist:
            return Response({'message': 'Object not found'}, status=status.HTTP_404_NOT_FOUND)

    def create(self, request, *args, **kwargs):
        try:
            email = getattr(request.user, 'email', None)
            contact_number = getattr(request.user, 'contact_number', None)

            register_instance = Register.objects.filter(
                Q(email=email) | Q(contact_number=contact_number)
            ).first()

            if not register_instance:
                return Response({"message": "User not found."}, status=status.HTTP_404_NOT_FOUND)

            if register_instance.is_member == 'false':
                return Response({"message": "Cannot add more details. Membership details are required."})

            image_locations = request.data.get('image_location', [])
            video_files = request.data.get('video', [])

            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            if not isinstance(video_files, list):
                video_files = [video_files]

            request.data['image_location'] = "null"
            request.data['video'] = "null"

            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_images, saved_videos = [], []
            entity_type = "village"

            village_name = serializer.instance.village_id.name

            for image in image_locations:
                if image and image != "null":
                    saved_image = save_image_to_azure(image, serializer.instance._id, village_name, entity_type)
                    if saved_image:
                        saved_images.append(saved_image)

            for video in video_files:
                if video and video != "null":
                    saved_video = save_video_to_azure(video, serializer.instance._id, village_name, entity_type)
                    if saved_video:
                        saved_videos.append(saved_video)

            if saved_images:
                serializer.instance.image_location = saved_images
            if saved_videos:
                serializer.instance.video = saved_videos
            if saved_images or saved_videos:
                serializer.instance.save()

            send_mail(
                'Added More Village Details',
                f'User ID: {request.user.id}\nCreated Time: {timezone.now().strftime("%Y-%m-%d %H:%M:%S")}\n'
                f'Added Details ID: {serializer.instance._id}\nVillage ID: {serializer.instance.village_id}',
                settings.EMAIL_HOST_USER,
                [settings.EMAIL_HOST_USER],
                fail_silently=False,
            )

            return Response({"message": "success", "result": serializer.data}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"message": "An error occurred.", "error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def update(self, request, pk=None):
        instance = self.get_object()

        try:
            image_locations = request.data.get('image_location', [])
            video_files = request.data.get('video', [])

            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            if not isinstance(video_files, list):
                video_files = [video_files]

            data = request.data.copy()
            data.pop('image_location', None)
            data.pop('video', None)

            serializer = AddVillageDetailsSerializer(instance, data=data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_images, saved_videos = [], []
            entity_type = "village"
            village_name = instance.village_id.name

            for image in image_locations:
                if image and image != "null":
                    saved_image = save_image_to_azure(image, instance._id, village_name, entity_type)
                    if saved_image:
                        saved_images.append(saved_image)

            for video in video_files:
                if video and video != "null":
                    saved_video = save_video_to_azure(video, instance._id, village_name, entity_type)
                    if saved_video:
                        saved_videos.append(saved_video)

            updated = False
            if saved_images:
                instance.image_location = saved_images
                updated = True
            if saved_videos:
                instance.video = saved_videos
                updated = True

            if updated:
                instance.save()

            return Response({
                "message": "updated successfully",
                "data": AddVillageDetailsSerializer(instance).data
            })

        except Exception as e:
            return Response({"message": "An error occurred.", "error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..models import AddVillageDetails, Village
from ..serializers import AddVillageDetailsSerializer
from ..utils import save_image_to_azure
from django.utils import timezone
from django.conf import settings
import json
class AddmorevillagedetailvillagemergeAPIView(APIView):
    def parse_images(self, raw):
        if isinstance(raw, list):
            return [img.strip().replace("\\", "/").lstrip("/") for img in raw if isinstance(img, str) and img.strip()]
        if not raw:
            return []
        s = str(raw).strip()
        try:
            lst = json.loads(s)
            if isinstance(lst, list):
                raw_list = lst
            elif isinstance(lst, str):
                raw_list = lst.split(",")
            else:
                raw_list = [str(lst)]
        except:
            raw_list = s.strip('[]"\'').split(",")
        return [img.strip().strip('"').strip("'").replace("\\", "/").lstrip("/") for img in raw_list if img.strip()]
    def put(self, request, village_id):
        new_desc = request.data.get("desc", "")
        new_images = request.data.get("image_location", [])
        try:
            village = Village.objects.filter(_id=village_id, status='ACTIVE').first()
            if not village:
                return Response({'message': 'Village not found', 'status': 404}, status=404)
            # Existing data
            old_desc = village.desc or ""
            old_imgs = self.parse_images(village.image_location)
            # Incoming data
            parsed_new_imgs = self.parse_images(new_images)
            # All previous records
            all_details = AddVillageDetails.objects.filter(village_id=village)
            all_descs = [d.desc.strip() for d in all_details if d.desc]
            all_imgs = []
            for d in all_details:
                all_imgs += self.parse_images(d.image_location)
            # Merging all content
            merged_desc = ", ".join(dict.fromkeys(filter(None, [old_desc.strip(), *all_descs, new_desc.strip()])))
            merged_paths = list(dict.fromkeys(old_imgs + all_imgs + parsed_new_imgs))
            # Construct full image URLs
            base_url = settings.FILE_URL  # Should be like: "https://sathayushstorage.blob.core.windows.net/sathayush/"
            full_image_urls = [base_url + p for p in merged_paths]
            # Save to Village
            village.desc = merged_desc
            village.image_location = merged_paths
            village.save()
            # Cleanup and store merged record
            all_details.delete()
            AddVillageDetails.objects.create(
                village_id=village,
                desc=merged_desc,
                image_location=merged_paths
            )
            return Response({
                "village_id": str(village._id),
                "name": village.name,
                "desc": merged_desc,
                "image_location": full_image_urls,
                "status": "updated"
            })
        except Exception as e:
            return Response({
                'message': 'Error occurred',
                'details': str(e),
                'status': 500
            }, status=500)
