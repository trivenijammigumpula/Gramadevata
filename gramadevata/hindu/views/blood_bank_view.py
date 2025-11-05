from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from ..models import BloodBank
from ..serializers import BloodBankSerializer
from ..utils import save_image_to_azure  # Assuming this function exists for handling image uploads

class BloodBankView(viewsets.ModelViewSet):
    queryset = BloodBank.objects.all()
    serializer_class = BloodBankSerializer
    # permission_classes = []  # Uncomment to apply authentication, if needed

    def list(self, request):
        filter_kwargs = {}

        # Add query params to filter
        for key, value in request.query_params.items():
            filter_kwargs[key] = value

        # Always filter by status='ACTIVE' in GET requests
        filter_kwargs['status'] = 'ACTIVE'

        try:
            queryset = BloodBank.objects.filter(**filter_kwargs)

            if not queryset.exists():
                return Response({
                    'message': 'Data not found',
                    'status': 404
                })

            serialized_data = BloodBankSerializer(queryset, many=True)
            return Response(serialized_data.data)
 
        except BloodBank.DoesNotExist:
            return Response({
                'message': 'Objects not found',
                'status': 404
            })

    def create(self, request, *args, **kwargs):
        try:
            image_locations = request.data.get('image_location', [])
            license_copies = request.data.get('license_copy', [])

            # Ensure both fields are lists
            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            if not isinstance(license_copies, list):
                license_copies = [license_copies]

            # Temporarily set to null
            request.data['image_location'] = "null"
            request.data['license_copy'] = "null"

            # Serialize and save
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_image_locations = []
            saved_license_copies = []
            entity_type = "bloodbank"

            # Save image_location files to Azure
            for image_location in image_locations:
                if image_location and image_location != "null":
                    saved = save_image_to_azure(
                        image_location,
                        serializer.instance._id,
                        serializer.instance.name,
                        entity_type
                    )
                    if saved:
                        saved_image_locations.append(saved)

            # Save license_copy files to Azure
            for license_copy in license_copies:
                if license_copy and license_copy != "null":
                    saved = save_image_to_azure(
                        license_copy,
                        serializer.instance._id,
                        serializer.instance.name + "_license",
                        entity_type
                    )
                    if saved:
                        saved_license_copies.append(saved)

            # Update model fields
            if saved_image_locations:
                serializer.instance.image_location = saved_image_locations
            if saved_license_copies:
                serializer.instance.license_copy = saved_license_copies

            serializer.instance.save()

            # Send email
            created_at = timezone.now()
            user_id = request.user.id if request.user.is_authenticated else "Anonymous"

            send_mail(
                'New Blood Bank Added',
                f'User ID: {user_id}\n'
                f'Created Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
                f'BloodBank ID: {serializer.instance._id}\n'
                f'BloodBank Name: {serializer.instance.name}',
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
            instance = BloodBank.objects.get(_id=pk, status='ACTIVE')
            serializer = self.get_serializer(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except BloodBank.DoesNotExist:
            return Response({
                "message": "BloodBank not found",
                "status": 404
            }, status=status.HTTP_404_NOT_FOUND)
