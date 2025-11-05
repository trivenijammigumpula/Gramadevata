from rest_framework import viewsets, status
from rest_framework.response import Response
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail

from ..models import VeterinaryHospital
from ..serializers import VeterinaryHospitalSerializer
from ..utils import save_image_to_azure  

class NearbyVeterinaryHospitalViewSet(viewsets.ModelViewSet):
    queryset = VeterinaryHospital.objects.all()
    serializer_class = VeterinaryHospitalSerializer

    def get_queryset(self):
        filter_kwargs = {'status': 'ACTIVE'}
        for key, value in self.request.query_params.items():
            filter_kwargs[key] = value
        return VeterinaryHospital.objects.filter(**filter_kwargs)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status != 'ACTIVE':
            return Response({'message': 'Data not found', 'status': 404}, status=404)
        return super().retrieve(request, *args, **kwargs)



    # def create(self, request, *args, **kwargs):
    #     try:
    #         image_locations = request.data.get('image_location', [])

    #         if not isinstance(image_locations, list):
    #             image_locations = [image_locations]

    #         # Temporarily set image_location to null before save
    #         request.data['image_location'] = "null"

    #         serializer = self.get_serializer(data=request.data)
    #         serializer.is_valid(raise_exception=True)
    #         serializer.save()

    #         saved_locations = []
    #         if image_locations and "null" not in image_locations:
    #             entity_type = "veterinary_hospital"

    #             for image in image_locations:
    #                 if image and image != "null":
    #                     saved_location = save_image_to_azure(
    #                         image,
    #                         serializer.instance._id,
    #                         serializer.instance.name,
    #                         entity_type
    #                     )
    #                     if saved_location:
    #                         saved_locations.append(saved_location)

    #         if saved_locations:
    #             serializer.instance.image_location = saved_locations
    #             serializer.instance.save()

    #         # Optional: send email notification
    #         created_at = timezone.now()
    #         if request.user and request.user.is_authenticated:
    #             send_mail(
    #                 'New Veterinary Hospital Added',
    #                 f'User ID: {request.user.id}\n'
    #                 f'Full Name: {request.user.get_full_name()}\n'
    #                 f'Created Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
    #                 f'Hospital ID: {serializer.instance._id}\n'
    #                 f'Hospital Name: {serializer.instance.name}',
    #                 settings.EMAIL_HOST_USER,
    #                 [settings.EMAIL_HOST_USER],
    #                 fail_silently=False,
    #             )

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
            image_locations = request.data.get('image_location', [])
            license_copies = request.data.get('license_copy', [])

            if not isinstance(image_locations, list):
                image_locations = [image_locations]

            if not isinstance(license_copies, list):
                license_copies = [license_copies]

            # Temporarily set fields to "null" for initial save
            request.data['image_location'] = "null"
            request.data['license_copy'] = "null"

            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_image_locations = []
            saved_license_copies = []

            # Upload image_location
            if image_locations and "null" not in image_locations:
                entity_type = "veterinary_hospital"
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

            # Upload license_copy
            if license_copies and "null" not in license_copies:
                entity_type = "veterinary_license"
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

            # Save uploaded paths
            if saved_image_locations:
                serializer.instance.image_location = saved_image_locations
            if saved_license_copies:
                serializer.instance.license_copy = saved_license_copies

            serializer.instance.save()

            # Optional email notification
            created_at = timezone.now()
            if request.user and request.user.is_authenticated:
                send_mail(
                    'New Veterinary Hospital Added',
                    f'User ID: {request.user.id}\n'
                    f'Full Name: {request.user.get_full_name()}\n'
                    f'Created Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
                    f'Hospital ID: {serializer.instance._id}\n'
                    f'Hospital Name: {serializer.instance.name}',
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
