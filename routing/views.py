from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import get_route

from .serializers import RouteRequestSerializer


class RouteAPIView(APIView):

    def post(self, request):

        serializer = RouteRequestSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        start = serializer.validated_data["start"]
        finish = serializer.validated_data["finish"]

        route_data = get_route(start, finish)

        return Response(route_data)