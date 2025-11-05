from rest_framework import viewsets,status
from ..models import AddGoshalaDetails,Register
from ..serializers import AddGoshalaDetailsSerializer
from rest_framework .response import Response
from ..utils import save_image_to_azure,send_mail,save_video_to_azure
from django.utils import timezone
from django.conf import settings
from rest_framework.permissions import IsAuthenticated




class AddGoshalaDetailsView(viewsets.ModelViewSet):
    queryset = AddGoshalaDetails.objects.all()
    serializer_class = AddGoshalaDetailsSerializer
    permission_classes = []

    def get_permissions(self):
        if self.request.method in ['GET', 'POST', 'PUT']:
            return [IsAuthenticated()]
        return super().get_permissions()



    def list(self, request):
        queryset = self.get_queryset().filter(status='ACTIVE')
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = AddGoshalaDetailsSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = AddGoshalaDetailsSerializer(queryset, many=True)
        return Response(serializer.data)

    
    def create(self, request, *args, **kwargs):
        try:
            email = getattr(request.user, 'email', None)
            contact_number = getattr(request.user, 'contact_number', None)
            register_instance = None

            if email:
                register_instance = Register.objects.filter(email=email).first()
            elif contact_number:
                register_instance = Register.objects.filter(contact_number=contact_number).first()

            if not register_instance:
                return Response({"message": "User not found."}, status=status.HTTP_404_NOT_FOUND)

            if register_instance.is_member == 'false':
                return Response({"message": "Cannot add more details. Membership details are required."})

            # Extract images and videos
            image_locations = request.data.get('image_location', [])
            video_files = request.data.get('video', [])  

            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            if not isinstance(video_files, list):
                video_files = [video_files]

            # Set placeholders to avoid errors
            request.data['image_location'] = "null"
            request.data['video'] = "null"

            # Serialize and save
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_videos = []
            saved_images = []

            # Process videos
            if video_files and "null" not in video_files:
                entity_type = "goshala"
                for video in video_files:
                    if video and video != "null":
                        saved_video = save_video_to_azure(video, serializer.instance._id, serializer.instance.goshala_id, entity_type)
                        if saved_video:
                            saved_videos.append(saved_video)

            # Process images
            if image_locations and "null" not in image_locations:
                entity_type = "goshala"
                for image in image_locations:
                    if image and image != "null":
                        saved_image = save_image_to_azure(image, serializer.instance._id, serializer.instance.goshala_id, entity_type)
                        if saved_image:
                            saved_images.append(saved_image)

            # Update instance with saved paths
            if saved_videos:
                serializer.instance.video = saved_videos
                serializer.instance.save()
            if saved_images:
                serializer.instance.image_location = saved_images
                serializer.instance.save()

            # Send email notification
            created_at = timezone.now()
            send_mail(
                'Added More goshala Details',
                f'User ID: {request.user.id}\nCreated Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
                f'Added Details ID: {serializer.instance._id}\goshala ID: {serializer.instance.goshala_id}',
                settings.EMAIL_HOST_USER,
                [settings.EMAIL_HOST_USER],
                fail_silently=False,
            )

            return Response({"message": "success", "result": serializer.data}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"message": "An error occurred.", "error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




    def retrieve(self, request, pk=None):
        try:
            instance = AddGoshalaDetails.objects.filter(_id=pk, status='ACTIVE').first()
            if not instance:
                return Response({'message': 'Object not found or inactive'}, status=status.HTTP_404_NOT_FOUND)

            serializer = AddGoshalaDetailsSerializer(instance)
            return Response(serializer.data)

        except Exception as e:
            return Response({'message': 'An error occurred', 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        
    def update(self, request, pk=None):
        instance = self.get_object()

        try:
            image_locations = request.data.get('image_location', [])
            video_files = request.data.get('video', [])

            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            if not isinstance(video_files, list):
                video_files = [video_files]

            # Remove media from request data before serializer
            data = request.data.copy()
            data.pop('image_location', None)
            data.pop('video', None)

            serializer = AddGoshalaDetailsSerializer(instance, data=data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_images = []
            saved_videos = []
            entity_type = "goshala"

            # Process image uploads
            if image_locations and "null" not in image_locations:
                for image in image_locations:
                    if image and image != "null":
                        saved_image = save_image_to_azure(image, instance._id, instance.goshala_id, entity_type)
                        if saved_image:
                            saved_images.append(saved_image)

            # Process video uploads
            if video_files and "null" not in video_files:
                for video in video_files:
                    if video and video != "null":
                        saved_video = save_video_to_azure(video, instance._id, instance.goshala_id, entity_type)
                        if saved_video:
                            saved_videos.append(saved_video)

            # Update instance with new media paths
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
                "data": AddGoshalaDetailsSerializer(instance).data
            })

        except Exception as e:
            return Response({"message": "An error occurred.", "error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
