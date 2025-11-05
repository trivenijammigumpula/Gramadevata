from rest_framework import viewsets, permissions
from ..models import TourOperator
from ..serializers import TourOperatorSerializer
from rest_framework import viewsets, status
from rest_framework.response import Response




class TourOperatorViewSet(viewsets.ModelViewSet):
    queryset = TourOperator.objects.all()
    serializer_class = TourOperatorSerializer



    def list(self, request):
            filter_kwargs = {}

            # Apply filters from query parameters
            for key, value in request.query_params.items():
                filter_kwargs[key] = value

            # Always filter ACTIVE status
            filter_kwargs['status'] = 'ACTIVE'

            queryset = TourOperator.objects.filter(**filter_kwargs)

            if not queryset.exists():
                return Response({
                    'message': 'No Tour Operators found',
                    'status': 404
                })

            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data)

    def retrieve(self, request, pk=None):
        try:
            # Fetch only if status is ACTIVE
            instance = TourOperator.objects.get(_id=pk, status='ACTIVE')
            serializer = self.get_serializer(instance)
            return Response(serializer.data)
        except TourOperator.DoesNotExist:
            return Response({
                'message': 'Tour Operator not found',
                'status': 404
            }, status=status.HTTP_404_NOT_FOUND)