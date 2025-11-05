from rest_framework import viewsets
from ..models import TourGuide
from ..serializers import TourGuideSerializer
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework import viewsets, status
from rest_framework.response import Response

class TourGuideViewSet(viewsets.ModelViewSet):
    queryset = TourGuide.objects.all()
    serializer_class = TourGuideSerializer

    def list(self, request):
            filter_kwargs = {}

            # Apply query parameter filters (e.g., ?location=xyz)
            for key, value in request.query_params.items():
                filter_kwargs[key] = value

            # Always filter by ACTIVE status
            filter_kwargs['status'] = 'ACTIVE'

            queryset = TourGuide.objects.filter(**filter_kwargs)

            if not queryset.exists():
                return Response({
                    'message': 'Data not found',
                    'status': 404
                })

            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data)

    def retrieve(self, request, pk=None):
        try:
            instance = TourGuide.objects.get(_id=pk, status='ACTIVE')
            serializer = self.get_serializer(instance)
            return Response(serializer.data)
        except TourGuide.DoesNotExist:
            return Response({
                'message': 'Tour Guide not found',
                'status': 404
            }, status=status.HTTP_404_NOT_FOUND)