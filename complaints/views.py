from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Complaint
from .serializers import ComplaintSerializer
from django.utils.timezone import now

class CreateComplaintView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ComplaintSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(status='PENDING')
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

class ResolveComplaintView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, complaint_id):
        complaint = Complaint.objects.get(id=complaint_id)
        complaint.status = 'RESOLVED'
        complaint.resolved_at = now()
        complaint.save()
        return Response({"message": "Complaint resolved"})
