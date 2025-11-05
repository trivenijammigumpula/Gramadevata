from ..serializers import *
from ..models import Village
from rest_framework import viewsets,status
from rest_framework .response import Response
from ..utils import CustomPagination
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from ..utils import save_image_to_folder,send_email, send_mail,save_image_to_azure,save_video_to_azure
from django.conf import settings
from django.utils import timezone
from django.db.models import Q
from rest_framework.decorators import api_view

from django.shortcuts import get_object_or_404




class VillageView(viewsets.ModelViewSet):
    queryset = Village.objects.all()
    serializer_class = VillageSerializer
    pagination_class = CustomPagination
    # permission_classes = [IsAuthenticated]
    # permission_classes = []
    
    # def get_permissions(self):
    #     if self.request.method in ['POST', 'PUT','GET']:
    #         return [IsAuthenticated()]
    #     return super().get_permissions()


    def get_queryset(self):
        return Village.objects.filter(status='ACTIVE')


    def list(self, request):
        filter_kwargs = {}

        for key, value in request.query_params.items():
            filter_kwargs[key] = value

        # if not filter_kwargs:
        #     return super().list(request)

        try:
            queryset = Village.objects.filter(**filter_kwargs,status='ACTIVE')
            
            if not queryset.exists():
                return Response({
                    'message': 'Data not found',
                    'status': 404
                })

            serialized_data = VillageSearchSerializer(queryset, many=True)
            return Response(serialized_data.data)

        except Village.DoesNotExist:
            return Response({
                'message': 'Objects not found',
                'status': 404
            })
        

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


    def create(self, request, *args, **kwargs):
        try:
            # Handle image upload
            image_locations = request.data.get('image_location', [])
            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            request.data['image_location'] = "null"

            # Handle video upload
            village_videos = request.data.get('village_video', [])
            if not isinstance(village_videos, list):
                village_videos = [village_videos]
            request.data['village_video'] = "null"

            # Save main village data
            serializer = VillageSerializer2(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_images = []
            saved_videos = []
            entity_type = "village"

            # Save images to Azure
            if image_locations and "null" not in image_locations:
                for image in image_locations:
                    if image and image != "null":
                        saved_location = save_image_to_azure(
                            image, serializer.instance._id, serializer.instance.name, entity_type
                        )
                        if saved_location:
                            saved_images.append(saved_location)

            # Save videos to Azure
            if village_videos and "null" not in village_videos:
                for video in village_videos:
                    if video and video != "null":
                        saved_location = save_video_to_azure(
                            video, serializer.instance._id, serializer.instance.name, entity_type
                        )
                        if saved_location:
                            saved_videos.append(saved_location)

            # Update model with saved paths
            if saved_images:
                serializer.instance.image_location = saved_images
            if saved_videos:
                serializer.instance.village_video = saved_videos
            if saved_images or saved_videos:
                serializer.instance.save()

            return Response({
                "message": "success",
                "result": serializer.data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                "message": "An error occurred.",
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    def update(self, request, *args, **kwargs):
        try:
            instance = get_object_or_404(Village, pk=kwargs.get('pk'))

            # Handle image upload
            image_locations = request.data.get('image_location', [])
            if not isinstance(image_locations, list):
                image_locations = [image_locations]
            request.data['image_location'] = "null"

            # Handle video upload
            village_videos = request.data.get('village_video', [])
            if not isinstance(village_videos, list):
                village_videos = [village_videos]
            request.data['village_video'] = "null"

            # Save village updates
            serializer = VillageSerializer2(instance, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            saved_images = []
            saved_videos = []
            entity_type = "village"

            # Save images to Azure
            if image_locations and "null" not in image_locations:
                for image in image_locations:
                    if image and image != "null":
                        saved_location = save_image_to_azure(
                            image, instance._id, instance.name, entity_type
                        )
                        if saved_location:
                            saved_images.append(saved_location)

            # Save videos to Azure
            if village_videos and "null" not in village_videos:
                for video in village_videos:
                    if video and video != "null":
                        saved_location = save_video_to_azure(
                            video, instance._id, instance.name, entity_type
                        )
                        if saved_location:
                            saved_videos.append(saved_location)

            # Update model with saved paths
            if saved_images:
                instance.image_location = saved_images
            if saved_videos:
                instance.village_video = saved_videos
            if saved_images or saved_videos:
                instance.save()

            return Response({
                "message": "success",
                "result": serializer.data
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "message": "An error occurred during update.",
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)







        
    # def create(self, request, *args, **kwargs):
    #     try:
    #         # Extract image_location from request data
    #         image_location = request.data.get('image_location')
            
    #         # Add the image_location back to the request data
    #         request.data['image_location'] = "null"

    #         # Serialize data and save
    #         print("sqwfrgth")
    #         serializer = VillageSerializer2(data=request.data)
    #         serializer.is_valid(raise_exception=True)
    #         print("asdfghj")
    #         serializer.save()
    #         print("qwertyu")
            
    #         if image_location and image_location != "null":
    #             saved_location = save_image_to_azure(image_location, serializer.instance._id, serializer.instance.name, "village")
    #             if saved_location:
    #                 serializer.instance.image_location = saved_location
    #                 serializer.instance.save()

    #         # Capture the current time
    #         created_at = timezone.now()

    #         # Send email to EMAIL_HOST_USER
    #         # send_mail(
    #         #     'New Temple Added',
    #         #     f'User ID: {request.user._id}\n'
    #         #     f'Full Name: {request.user.name()}\n'
    #         #     f'Created Time: {created_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
    #         #     f'Temple ID: {serializer.instance._id}\n'
    #         #     f'Temple Name: {serializer.instance.name}',
    #         #     settings.EMAIL_HOST_USER,
    #         #     [settings.EMAIL_HOST_USER],
    #         #     fail_silently=False,
    #         # )

    #         return Response({
    #             "message": "success",
    #             "result": serializer.data
    #         }, status=status.HTTP_201_CREATED)

    #     except Exception as e:
    #         return Response({
    #             "message": "An error occurred.",
    #             "error": str(e)
    #         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # def update(self, request, *args, **kwargs):
    #     try:
    #         # Fetch the village instance regardless of status
    #         instance = get_object_or_404(Village, pk=kwargs.get('pk'))

    #         # Extract image_location from the request
    #         image_location = request.data.get('image_location')

    #         # If no new image provided, retain the old image_location
    #         if not image_location:
    #             request.data['image_location'] = instance.image_location or "null"
    #         else:
    #             request.data['image_location'] = "null"

    #         # Serialize and validate the update data
    #         serializer = VillageSerializer2(instance, data=request.data, partial=True)
    #         serializer.is_valid(raise_exception=True)
    #         serializer.save()

    #         # If a new image is provided, save it to Azure and update the instance
    #         if image_location and image_location != "null":
    #             saved_location = save_image_to_azure(
    #                 image_location, instance._id, instance.name, "village"
    #             )
    #             if saved_location:
    #                 instance.image_location = saved_location
    #                 instance.save()

    #         # Timestamp for logging or email purposes
    #         updated_at = timezone.now()

    #         # Optionally send email
    #         # send_mail(
    #         #     'Village Updated',
    #         #     f'User ID: {request.user._id}\n'
    #         #     f'Full Name: {request.user.name()}\n'
    #         #     f'Updated Time: {updated_at.strftime("%Y-%m-%d %H:%M:%S")}\n'
    #         #     f'Village ID: {instance._id}\n'
    #         #     f'Village Name: {instance.name}',
    #         #     settings.EMAIL_HOST_USER,
    #         #     [settings.EMAIL_HOST_USER],
    #         #     fail_silently=False,
    #         # )

    #         return Response({
    #             "message": "success",
    #             "result": serializer.data
    #         }, status=status.HTTP_200_OK)

    #     except Exception as e:
    #         return Response({
    #             "message": "An error occurred during update.",
    #             "error": str(e)
    #         }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)






class GetVillages(viewsets.ModelViewSet):
    queryset = Village.objects.all().filter(status='ACTIVE')
    serializer_class = VillageSerializer
    pagination_class = CustomPagination
    permission_classes = []
    
    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', ]:
            return [IsAuthenticated()]
        return super().get_permissions()

    def list(self, request):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = VillageSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = VillageSerializer(queryset, many=True)
        return Response(serializer.data)




@api_view(['GET'])
def search_village(request):
    village_name = request.GET.get('village_name')
    country_id = request.GET.get('country_id')
    state_id = request.GET.get('state_id')
    district_id = request.GET.get('district_id')
    
    # Base query with exact match on village name
    base_query = Q(name__iexact=village_name)

    # Apply filters based on user input
    if country_id:
        base_query &= Q(block__district__state__country__pk=country_id)
    if state_id:
        base_query &= Q(block__district__state__pk=state_id)
    if district_id:
        base_query &= Q(block__district__pk=district_id)

    # Retrieve the villages based on the current filters
    villages = Village.objects.filter(base_query).select_related(
        'block__district__state__country'
    )

    # Count the exact matches and proceed based on result counts
    exact_match_count = villages.count()

    # If there are more than 10 exact matches without country filter, prompt to select country
    if exact_match_count > 10 and not country_id:
        countries = Village.objects.filter(name__iexact=village_name).values(
            'block__district__state__country__pk', 'block__district__state__country__name'
        ).distinct()
        return Response({
            "message": "There are more than 10 exact matches. Please narrow your search by selecting a country.",
            "countries": list(countries)
        })

    # If there are still more than 10 exact matches after selecting country, prompt to select state
    if exact_match_count > 10 and not state_id:
        states = Village.objects.filter(
            name__iexact=village_name, block__district__state__country__pk=country_id
        ).values('block__district__state__pk', 'block__district__state__name').distinct()
        return Response({
            "message": "There are more than 10 exact matches. Please narrow your search by selecting a state.",
            "states": list(states)
        })

    # If there are still more than 10 exact matches after selecting state, prompt to select district
    if exact_match_count > 10 and not district_id:
        districts = Village.objects.filter(
            name__iexact=village_name, 
            block__district__state__country__pk=country_id,
            block__district__state__pk=state_id
        ).values('block__district__pk', 'block__district__name').distinct()
        return Response({
            "message": "There are more than 10 exact matches. Please narrow your search by selecting a district.",
            "districts": list(districts)
        })

    # If the matches are 10 or fewer after filtering, return the results
    serializer = VillageSearchSerializer(villages, many=True)
    return Response(serializer.data)



from rest_framework.views import APIView




class InactiveVillageAPIView(APIView):
    """API to get only INACTIVE villages"""

    def get(self, request):
        filter_kwargs = {}

        for key, value in request.query_params.items():
            filter_kwargs[key] = value

        try:
            queryset = Village.objects.filter(**filter_kwargs, status='INACTIVE')

            if not queryset.exists():
                return Response({'message': 'Data not found', 'status': 404}, status=status.HTTP_404_NOT_FOUND)

            serialized_data = VillageSerializer(queryset, many=True)
            return Response(serialized_data.data, status=status.HTTP_200_OK)

        except Village.DoesNotExist:
            return Response({'message': 'Objects not found', 'status': 404}, status=status.HTTP_404_NOT_FOUND)
        



from rest_framework import generics, status



class GetInactiveVillageByFieldView(generics.GenericAPIView):
    serializer_class = VillageSerializer
    # permission_classes = []

    # def get_permissions(self):
    #     if self.request.method in ['GET', 'POST', 'PUT']:
    #         return [IsAuthenticated()]
    #     return super().get_permissions()

    def get(self, request, input_value, field_name):
        try:
            field_names = [field.name for field in Village._meta.get_fields()]

            if field_name in field_names:
                filter_kwargs = {field_name: input_value}
                queryset = Village.objects.filter(**filter_kwargs, status='INACTIVE')

                if not queryset.exists():
                    return Response({'message': 'Village not found', 'status': 404}, status=status.HTTP_404_NOT_FOUND)

                serializer = VillageSerializer(queryset, many=True, context={'request': request})
                return Response(serializer.data, status=status.HTTP_200_OK)

            else:
                return Response({
                    'message': f"Invalid field name: '{field_name}'",
                    'status': 400
                }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({
                'message': 'Something went wrong',
                'error': str(e),
                'status': 500
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)





from django.core.cache import cache

from rest_framework import generics
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.db.models import Q
from ..models import Village
from ..serializers import VillageSerializer  # You need a serializer for Village


# class GetVillagesByLocation(generics.ListAPIView):
#     serializer_class = VillageSerializer3
#     pagination_class = CustomPagination

#     def get_queryset(self):
#         input_value = self.request.query_params.get('input_value')
#         if not input_value:
#             raise ValidationError("input_value is required.")

#         # Use a cache key specific to the input_value
#         cache_key = f"villages_by_location_{input_value}"
#         cached_queryset = cache.get(cache_key)

#         if cached_queryset is not None:
#             return cached_queryset

#         location_filter = Q()
#         location_filter |= Q(block__district__state__country__pk=input_value)  # Country level
#         location_filter |= Q(block__district__state__pk=input_value)           # State level
#         location_filter |= Q(block__district__pk=input_value)                  # District level
#         location_filter |= Q(block__pk=input_value)                            # Block level

#         queryset = Village.objects.filter(location_filter).select_related(
#             'block__district__state__country'
#         ).order_by('name')

#         # Cache the result for 1 hour (3600 seconds)
#         cache.set(cache_key, queryset, timeout=3600)

#         return queryset

#     def list(self, request, *args, **kwargs):
#         queryset = self.get_queryset()

#         # Apply pagination
#         page = self.paginate_queryset(queryset)
#         if page is not None:
#             serializer = self.get_serializer(page, many=True)
#             return self.get_paginated_response(serializer.data)

#         # Fallback if pagination is not used
#         serializer = self.get_serializer(queryset, many=True)
#         return Response(serializer.data)






from rest_framework.filters import SearchFilter


# class GetVillagesByLocation(generics.ListAPIView):
#     serializer_class = VillageSerializer3
#     pagination_class = CustomPagination
#     filter_backends = [SearchFilter]  # Enable search only
#     search_fields = ['name']          # Search will be applied only on the 'name' field

#     def get_queryset(self):
#         input_value = self.request.query_params.get('input_value')
#         if not input_value:
#             raise ValidationError("input_value is required.")

#         location_filter = Q()
#         location_filter |= Q(block__district__state__country__pk=input_value) 
#         location_filter |= Q(block__district__state__pk=input_value)          
#         location_filter |= Q(block__district__pk=input_value)                 
#         location_filter |= Q(block__pk=input_value)                           

#         return Village.objects.filter(location_filter).only(
#             '_id', 'name', 'image_location'
#         ).order_by('name')

#     def list(self, request, *args, **kwargs):
#         input_value = request.query_params.get('input_value')
#         if not input_value:
#             raise ValidationError("input_value is required.")

#         cache_key = f"villages_by_location_response_{input_value}_{request.query_params.get('search', '')}"
#         cached_response = cache.get(cache_key)
#         if cached_response:
#             return Response(cached_response)

#         queryset = self.filter_queryset(self.get_queryset())  # Make sure search is applied here
#         page = self.paginate_queryset(queryset)

#         if page is not None:
#             serializer = self.get_serializer(page, many=True)
#             response_data = self.get_paginated_response(serializer.data).data
#         else:
#             serializer = self.get_serializer(queryset, many=True)
#             response_data = serializer.data

#         cache.set(cache_key, response_data, timeout=3600)
#         return Response(response_data)

# village  individual page code

from django.db.models import Case, When, IntegerField

# class GetVillagesByLocation(generics.ListAPIView):
#     serializer_class = VillageSerializer3
#     pagination_class = CustomPagination
#     filter_backends = [SearchFilter]
#     search_fields = ['name']

#     PRIORITY_VILLAGE_IDS = [
#         "51c77edf-f74d-4024-9119-9b879dceb07f",
#         "aaba3194-338c-4522-a8eb-0c04bcbd0fb6",
#         "43a47731-da3d-4931-a8a7-caaaa56be38c",
#         "cffb9e2b-287a-4512-ac9a-65a987e19db7",
#         "480f0f80-d0b2-11ee-b617-0242ac110002",
#         "0d6e0775-f7f6-4a90-8972-10f128a18f0e",
#         "0267c966-d0b3-11ee-b617-0242ac110002",
#         "48d9816e-c458-4270-a363-5e596cf3ef57",
#         "a7c6f02b-d0b1-11ee-b617-0242ac110002",
#         "ef9395be-ff1f-4fc7-a810-26ff52a61f2b",
#         "ae906f45-d0b1-11ee-b617-0242ac110002",
#         "00baa664-51ff-496c-96a7-8bf9cfee2678",
#         "27d604ce-d0b3-11ee-b617-0242ac110002",
#         "27d1413f-d0b3-11ee-b617-0242ac110002",
#         "49b66b22-afc6-44c9-9c81-c4ca952ab5e8",
#         "9ed8a1bb-71ef-4ff1-b986-b9c25b7dbd13",
#         "eebd1bb8-3208-4b1e-8936-c0b896dc2d6f",
#         "29de52c0-d0b3-11ee-b617-0242ac110002",
#         "be8809e8-204e-4f20-8185-111e12437800",
#         "5c9b6167-7993-44dc-a878-cfcfee7b125a",
#         "874ced1c-41c9-4801-9811-6c29489d651d",
#         "e562cf2b-26ea-4eb4-94af-494881aca529",
#         "497a2f91-db4e-41c1-81c6-d2f3a480d8fb",
#         "34b91f71-cac0-4e5e-91b8-5f2671699fe6",
#         "fb7b809b-96f8-4982-93c9-060de7e65fa3",
#         "70acb545-d0b2-11ee-b617-0242ac110002",
#         "75e11cfe-b35d-4dd4-9d06-739084b9b5bc",
#         "4347dd33-279f-46da-b829-32f5a12ea1b2",
#         "fc3014e0-8299-4720-b86a-24eca440ff40",
#         "9dbeea46-b839-4807-ad33-411b3a675919",
#         "bd78b45f-d0b2-11ee-b617-0242ac110002",
#         "0eb1f66b-d0b3-11ee-b617-0242ac110002",
#         "0ef10d9a-d0b3-11ee-b617-0242ac110002",
#         "e86c5983-d0b2-11ee-b617-0242ac110002",
#         "ed492969-d0b2-11ee-b617-0242ac110002",
#         "24c4b1c5-d0b3-11ee-b617-0242ac110002",
#         "ab47aeb7-ed35-4db7-8792-0141ff695bb3",
#         "ac850854-d0b2-11ee-b617-0242ac110002",
#         "35978624-d0b3-11ee-b617-0242ac110002",
#         "cffb9e2b-287a-4512-ac9a-65a987e19db8",
#         "d07403d9-7616-4cad-9411-df6f4ef0dd3f",
#         "5c610652-d4a6-4919-8860-d156e5843318",
#         "4a4e090a-666d-40a1-a24c-4c5044262d9c",
#         "b1ab1f51-0dcc-4e7d-8268-d2136835c596",
#         "6a282f22-7326-420d-88e8-efeed5dd51ee",
#         "0ac938b1-d0b2-11ee-b617-0242ac110002",
#         "c9921df5-2eb2-4c2d-b4eb-651b1b30e563",
#         "edc5f9f3-d0b1-11ee-b617-0242ac110002",
#         "deed75e6-d0b1-11ee-b617-0242ac110002",
#         "36a0e14f-d0b3-11ee-b617-0242ac110002",
#         "598b495a-d0b2-11ee-b617-0242ac110002",
#         "fa3ba45e-d0b2-11ee-b617-0242ac110002",
#         "78ae3939-6d2f-4936-8ff4-b544647c70b7"

#             ]

#     def get_queryset(self):
#         input_value = self.request.query_params.get('input_value')
#         if not input_value:
#             raise ValidationError("input_value is required.")

#         location_filter = Q()
#         location_filter |= Q(block__district__state__country__pk=input_value)
#         location_filter |= Q(block__district__state__pk=input_value)
#         location_filter |= Q(block__district__pk=input_value)
#         location_filter |= Q(block__pk=input_value)

#         queryset = Village.objects.filter(location_filter)

#         # Add priority ordering logic
#         priority_cases = [
#             When(_id=uuid, then=pos)
#             for pos, uuid in enumerate(self.PRIORITY_VILLAGE_IDS)
#         ]
#         queryset = queryset.annotate(
#             priority=Case(
#                 *priority_cases,
#                 default=len(self.PRIORITY_VILLAGE_IDS),
#                 output_field=IntegerField()
#             )
#         ).only('_id', 'name', 'image_location').order_by('priority', 'name')

#         return queryset







class GetVillagesByLocation(generics.ListAPIView):
    serializer_class = VillageSerializer3
    pagination_class = CustomPagination
    filter_backends = [SearchFilter]  
    search_fields = ['name']  

    PRIORITY_VILLAGE_IDS = [
        "51c77edf-f74d-4024-9119-9b879dceb07f",
        "1ce1e51e-c342-474c-a088-ca5d627675b9",
        "decae7ff-18a9-452a-a148-ad1ae8c51254",
        "823149ee-5416-4727-bd63-ac3854fa0e0b",
        "a1f8be42-e035-4b7b-876c-c41e04bccc59",
        "857202dd-5088-4c66-a4cd-f9b2c3d1f758",
        "3dd8de93-d0b2-11ee-b617-0242ac110002",
        "0bc46308-7eb0-4fea-ae89-15351b552976",
        "3c71da65-f9f5-4138-a616-671aa4029a71",
        "72663464-d855-4fb0-a1e9-92620d2fd414",
        "be8809e8-204e-4f20-8185-111e12437800",
        "aaba3194-338c-4522-a8eb-0c04bcbd0fb6",
        "9ed8a1bb-71ef-4ff1-b986-b9c25b7dbd13",
        "27d1413f-d0b3-11ee-b617-0242ac110002",
        "27d604ce-d0b3-11ee-b617-0242ac110002",
        "9ed8a1bb-71ef-4ff1-b986-b9c25b7dbd13",
        "cffb9e2b-287a-4512-ac9a-65a987e19db7",
        "480f0f80-d0b2-11ee-b617-0242ac110002",
        "bd78b45f-d0b2-11ee-b617-0242ac110002",
        "0eb1f66b-d0b3-11ee-b617-0242ac110002",
        "0ef10d9a-d0b3-11ee-b617-0242ac110002",
        "e86c5983-d0b2-11ee-b617-0242ac110002",
        "24c4b1c5-d0b3-11ee-b617-0242ac110002",
        "ab47aeb7-ed35-4db7-8792-0141ff695bb3",
        "0267c966-d0b3-11ee-b617-0242ac110002",
        "d07403d9-7616-4cad-9411-df6f4ef0dd3f",
        "5c610652-d4a6-4919-8860-d156e5843318",
        "4a4e090a-666d-40a1-a24c-4c5044262d9c",
        "b1ab1f51-0dcc-4e7d-8268-d2136835c596",
        "6a282f22-7326-420d-88e8-efeed5dd51ee",
        "c9921df5-2eb2-4c2d-b4eb-651b1b30e563",
        "edc5f9f3-d0b1-11ee-b617-0242ac110002",
        "deed75e6-d0b1-11ee-b617-0242ac110002",
        "36a0e14f-d0b3-11ee-b617-0242ac110002",
        "598b495a-d0b2-11ee-b617-0242ac110002",
        "fa3ba45e-d0b2-11ee-b617-0242ac110002",
        "43a47731-da3d-4931-a8a7-caaaa56be38c",
        "aaba3194-338c-4522-a8eb-0c04bcbd0fb6",
        "49b66b22-afc6-44c9-9c81-c4ca952ab5e8",
        "fc3014e0-8299-4720-b86a-24eca440ff40",
        "9dbeea46-b839-4807-ad33-411b3a675919",
        "ed492969-d0b2-11ee-b617-0242ac110002",
        "ef9395be-ff1f-4fc7-a810-26ff52a61f2b",
        "6bdef3c4-6b31-4838-ae94-096a72b116bd",
        "fb7b809b-96f8-4982-93c9-060de7e65fa3",
        "ac5648e7-d0b1-11ee-b617-0242ac110002",
        "00baa664-51ff-496c-96a7-8bf9cfee2678",
        "ae906f45-d0b1-11ee-b617-0242ac110002",
        "1697ce61-5765-4078-879a-6bc40edb2f67",
        "bd04832f-9a83-45f1-ac33-a8c932259b58",
        "3a271c28-d0b3-11ee-b617-0242ac110002"

    ]

    def get_queryset(self):
        input_value = self.request.query_params.get('input_value')
        if not input_value:
            raise ValidationError("input_value is required.")

        location_filter = Q()
        location_filter |= Q(block__district__state__country__pk=input_value)
        location_filter |= Q(block__district__state__pk=input_value)
        location_filter |= Q(block__district__pk=input_value)
        location_filter |= Q(block__pk=input_value)

        queryset = Village.objects.filter(
            location_filter,
            status='ACTIVE'
        ).select_related(
            'block__district__state__country'
        ).only(
            '_id', 'name', 'image_location',
            'block__name',
            'block__district__name',
            'block__district__state__name',
            'block__district__state__country__name'
        )



        preserved_order = Case(
            *[When(pk=pk, then=pos) for pos, pk in enumerate(self.PRIORITY_VILLAGE_IDS)],
            default=len(self.PRIORITY_VILLAGE_IDS),
            output_field=IntegerField()
        )

        return queryset.order_by(preserved_order, 'name')

    def list(self, request, *args, **kwargs):
        input_value = request.query_params.get('input_value')
        if not input_value:
            raise ValidationError("input_value is required.")

        search_query = request.query_params.get('search', '').strip()
        page_number = request.query_params.get('page', 1)
        cache_key = f"villages_by_location_{input_value}_{search_query}_page{page_number}"

        cached_response = cache.get(cache_key)
        if cached_response:
            return Response(cached_response)

        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response_data = self.get_paginated_response(serializer.data).data
        else:
            serializer = self.get_serializer(queryset, many=True)
            response_data = serializer.data

        cache.set(cache_key, response_data, timeout=3600)
        return Response(response_data)
    









from django.http import JsonResponse
from rest_framework.views import APIView
import json
import re
from ..models import Temple, Goshala, Village, TempleNearbyTourismPlace, Event
class ShareContentView(APIView):
    def get_model_and_url(self, content_type):
        mapping = {
            "temple": (Temple, "templedetailsview"),
            "goshala": (Goshala, "getbygoshala"),
            "village": (Village, "villages"),
            "tourism": (TempleNearbyTourismPlace, "tourism-places"),
            "event": (Event, "detailviewevent"),
        }
        return mapping.get(content_type.lower())
    def clean_image_path(self, path):
        """
        Cleans unwanted characters from the image path.
        Removes quotes, brackets, and escaped slashes.
        """
        if not path:
            return None
        # Remove outer quotes and brackets if present
        cleaned = str(path).strip()
        cleaned = re.sub(r'^["\'\[\]]+|["\'\[\]]+$', '', cleaned)
        return cleaned
    def get(self, request, content_type, content_id):
        try:
            model_info = self.get_model_and_url(content_type)
            if not model_info:
                return JsonResponse({
                    "status": "error",
                    "message": "Invalid content type"
                }, status=400)
            ModelClass, url_path = model_info
            obj = ModelClass.objects.get(_id=content_id)
            share_url = f"https://gramadevata.com/{url_path}/{content_id}"
            image_url = None
            image_data = getattr(obj, 'image_location', None)
            if image_data:
                try:
                    if isinstance(image_data, str):
                        try:
                            image_paths = json.loads(image_data)
                            if isinstance(image_paths, list) and image_paths:
                                raw_path = image_paths[0]
                            else:
                                raw_path = image_data
                        except json.JSONDecodeError:
                            raw_path = image_data
                    elif isinstance(image_data, list) and image_data:
                        raw_path = image_data[0]
                    else:
                        raw_path = None
                    if raw_path:
                        cleaned_path = self.clean_image_path(raw_path)
                        image_url = f"https://sathayushstorage.blob.core.windows.net/sathayush/{cleaned_path}"
                except Exception as e:
                    print(f"Image processing error: {e}")
                    image_url = None
            share_message = {
                "_id": getattr(obj, '_id', 'No _id'),
                "name": getattr(obj, 'name', 'No name'),
                "desc": getattr(obj, 'desc', 'No desc'),
                "image": image_url,
                "share_url": share_url,
            }
            return JsonResponse({"status": "success", "data": share_message}, status=200)
        except ModelClass.DoesNotExist:
            return JsonResponse({
                "status": "error",
                "message": f"{content_type.title()} not found"
            }, status=404)
        except Exception as e:
            print(f"Unexpected error: {e}")
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=500)