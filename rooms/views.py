from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

from .models import Room
from .serializers import RoomSerializer


class AvailableRoomsView(ListAPIView):
    permission_classes = [AllowAny]
    queryset = Room.objects.filter(is_available=True)
    serializer_class = RoomSerializer
