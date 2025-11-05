from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from ..models import TempleNearbyHotel
from ..serializers import TempleNearbyHotelSerializer
from ..utils import save_image_to_azure  # Assuming this function exists for handling image uploads

class TempleNearbyHotelView(viewsets.ModelViewSet):
    queryset = TempleNearbyHotel.objects.all()
    serializer_class = TempleNearbyHotelSerializer
    # permission_classes = []  # Uncomment to apply authentication, if needed

    def list(self, request):
        filter_kwargs = {}

        # Add query params to filter
        for key, value in request.query_params.items():
            filter_kwargs[key] = value

        # Always filter by status='ACTIVE' in GET requests
        filter_kwargs['status'] = 'ACTIVE'

        try:
            queryset = TempleNearbyHotel.objects.filter(**filter_kwargs)

            if not queryset.exists():
                return Response({
                    'message': 'Data not found',
                    'status': 404
                })

            serialized_data = TempleNearbyHotelSerializer(queryset, many=True)
            return Response(serialized_data.data)
 
        except TempleNearbyHotel.DoesNotExist:
            return Response({
                'message': 'Objects not found',
                'status': 404
            })

    # def create(self, request, *args, **kwargs):
    #     try:
    #         # Extract image_location from request data
    #         image_locations = request.data.get('image_location', [])

    #         # If image_location is not a list, convert it to a list
    #         if not isinstance(image_locations, list):
    #             image_locations = [image_locations]

    #         # Temporarily set image_location to "null" for serializer
    #         request.data['image_location'] = "null"

    #         # Serialize data and save
    #         serializer = self.get_serializer(data=request.data)
    #         serializer.is_valid(raise_exception=True)
    #         serializer.save()

    #         saved_locations = []  # To store valid saved locations

    #         # Check if image locations exist and are not null
    #         if image_locations and "null" not in image_locations:
    #             entity_type = "hotels"

    #             # Process each image location
    #             for image_location in image_locations:
    #                 if image_location and image_location != "null":
    #                     saved_location = save_image_to_azure(
    #                         image_location,
    #                         serializer.instance._id,
    #                         serializer.instance.name,
    #                         entity_type
    #                     )
    #                     if saved_location:
    #                         saved_locations.append(saved_location)  # Add to list

    #         # If there are saved locations, update the instance's image_location field
    #         if saved_locations:
    #             serializer.instance.image_location = saved_locations  # Save as a list
    #             serializer.instance.save()

    #         created_at = timezone.now()
    #         user_id = request.user.id if request.user.is_authenticated else "Anonymous"

    #         # Send email to EMAIL_HOST_USER (you can modify this part as needed)
    #         send_mail(
    #             'New Temple Nearby Hotel Added',
    #             f'User ID: {user_id}\n'
    #             f'Created Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
    #             f'Hotel ID: {serializer.instance._id}\n'
    #             f'Hotel Name: {serializer.instance.name}',
    #             settings.EMAIL_HOST_USER,
    #             [settings.EMAIL_HOST_USER],
    #             fail_silently=False,
    #         )

    #         return Response({
    #             "message": "success",
    #             "result": serializer.data
    #         }, status=status.HTTP_201_CREATED)

    #     except Exception as e:
    #         return Response({
    #             "message": "An error occurred.",
    #             "error": str(e)
    #         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    def create(self, request, *args, **kwargs):
        try:
            # Extract image_location and license_copy from request data
            image_locations = request.data.get('image_location', [])
            license_copies = request.data.get('license_copy', [])

            # Ensure both are lists
            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            if not isinstance(license_copies, list):
                license_copies = [license_copies]

            # Temporarily set them to "null" for serializer
            request.data['image_location'] = "null"
            request.data['license_copy'] = "null"

            # Serialize and save
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_image_locations = []
            saved_license_copies = []

            # Save image locations
            if image_locations and "null" not in image_locations:
                entity_type = "hotels"
                for image in image_locations:
                    if image and image != "null":
                        saved_location = save_image_to_azure(
                            image,
                            serializer.instance._id,
                            serializer.instance.name,
                            entity_type
                        )
                        if saved_location:
                            saved_image_locations.append(saved_location)

            # Save license copies
            if license_copies and "null" not in license_copies:
                entity_type = "hotel_license"
                for license_file in license_copies:
                    if license_file and license_file != "null":
                        saved_location = save_image_to_azure(
                            license_file,
                            serializer.instance._id,
                            serializer.instance.name,
                            entity_type
                        )
                        if saved_location:
                            saved_license_copies.append(saved_location)

            # Save fields to model
            if saved_image_locations:
                serializer.instance.image_location = saved_image_locations
            if saved_license_copies:
                serializer.instance.license_copy = saved_license_copies
            serializer.instance.save()

            # Email notification
            created_at = timezone.now()
            user_id = request.user.id if request.user.is_authenticated else "Anonymous"

            send_mail(
                'New Temple Nearby Hotel Added',
                f'User ID: {user_id}\n'
                f'Created Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
                f'Hotel ID: {serializer.instance._id}\n'
                f'Hotel Name: {serializer.instance.name}',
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
            instance = TempleNearbyHotel.objects.get(_id=pk, status='ACTIVE')
            serializer = self.get_serializer(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except TempleNearbyHotel.DoesNotExist:
            return Response({
                "message": "Hotel not found",
                "status": 404
            }, status=status.HTTP_404_NOT_FOUND)
