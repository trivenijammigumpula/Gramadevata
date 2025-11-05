from ..serializers import CountrySerializer,CountrySerializer1
from ..models import Country
from rest_framework import viewsets
from rest_framework .response import Response
from rest_framework.permissions import IsAuthenticated



class CountryVIews(viewsets.ModelViewSet):
    queryset = Country.objects.all()
    serializer_class = CountrySerializer
    # permission_classes = []
    
    # def get_permissions(self):
    #     if self.request.method in ['POST', 'PUT']:
    #         return [IsAuthenticated()]
    #     return super().get_permissions()


    def list(self, request):
        filter_kwargs = {}
        print("kojhbv")

        for key, value in request.query_params.items():
            filter_kwargs[key] = value

        # if not filter_kwargs:
        #     return super().list(request)

        try:
            queryset = Country.objects.filter(**filter_kwargs)
            
            if not queryset.exists():
                return Response({
                    'message': 'Data not found',
                    'status': 404
                })

            serialized_data = CountrySerializer1(queryset, many=True)
            return Response(serialized_data.data)

        except Country.DoesNotExist:
            return Response({
                'message': 'Objects not found',
                'status': 404
            })