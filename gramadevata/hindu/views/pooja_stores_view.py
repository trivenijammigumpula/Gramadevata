from rest_framework import status, viewsets
from rest_framework.response import Response
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from ..models import PoojaStore
from ..serializers import PoojaStoreSerializer
from ..utils import save_image_to_azure  # Assuming this function exists for handling image uploads

class PoojaStoreView(viewsets.ModelViewSet):
    queryset = PoojaStore.objects.all()
    serializer_class = PoojaStoreSerializer
    # permission_classes = []  # Uncomment to apply authentication if needed

    def list(self, request):
        filter_kwargs = {}

        # Collect query params into filter kwargs
        for key, value in request.query_params.items():
            filter_kwargs[key] = value

        # Always ensure status='ACTIVE'
        filter_kwargs['status'] = 'ACTIVE'

        try:
            queryset = PoojaStore.objects.filter(**filter_kwargs)

            if not queryset.exists():
                return Response({
                    'message': 'Data not found',
                    'status': 404
                })

            serialized_data = PoojaStoreSerializer(queryset, many=True)
            return Response(serialized_data.data)

        except PoojaStore.DoesNotExist:
            return Response({
                'message': 'Objects not found',
                'status': 404
            })

    def create(self, request, *args, **kwargs):
        try:
            # Extract image_location from request data
            image_locations = request.data.get('image_location', [])

            # If image_location is not a list, convert it to a list
            if not isinstance(image_locations, list):
                image_locations = [image_locations]

            # Temporarily set image_location to "null" for serializer
            request.data['image_location'] = "null"

            # Serialize data and save
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_locations = []  # To store valid saved locations

            # Check if image locations exist and are not null
            if image_locations and "null" not in image_locations:
                entity_type = "pooja_store"

                # Process each image location
                for image_location in image_locations:
                    if image_location and image_location != "null":
                        saved_location = save_image_to_azure(
                            image_location,
                            serializer.instance._id,
                            serializer.instance.name,
                            entity_type
                        )
                        if saved_location:
                            saved_locations.append(saved_location)  # Add to list

            # If there are saved locations, update the instance's image_location field
            if saved_locations:
                serializer.instance.image_location = saved_locations  # Save as a list
                serializer.instance.save()

            created_at = timezone.now()
            user_id = request.user.id if request.user.is_authenticated else "Anonymous"

            # Send email to EMAIL_HOST_USER (you can modify this part as needed)
            send_mail(
                'New pooja store Added',
                f'User ID: {user_id}\n'
                f'Created Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
                f'Tourism Place ID: {serializer.instance._id}\n'
                f'Tourism Place Name: {serializer.instance.name}',
                settings.EMAIL_HOST_USER,
                [settings.EMAIL_HOST_USER],
                fail_silently=False,
            )

            return Response({
                "message": "success",
                "result": serializer.data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                "message": "An error occurred.",
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




    def retrieve(self, request, pk=None):
        try:
            instance = PoojaStore.objects.get(_id=pk, status='ACTIVE')
            serializer = self.get_serializer(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except PoojaStore.DoesNotExist:
            return Response({
                "message": " pooja store not found",
                "status": 404
            }, status=status.HTTP_404_NOT_FOUND)
