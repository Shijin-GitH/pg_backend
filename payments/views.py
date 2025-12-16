from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import RentPayment, Deposit
from .serializers import RentPaymentSerializer, DepositSerializer
from django.utils.timezone import now

class PayRentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = RentPaymentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(payment_status='PAID', payment_date=now())
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

class ResolveDepositView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, deposit_id):
        deposit = Deposit.objects.get(id=deposit_id)
        deposit.status = 'RESOLVED'
        deposit.resolved_date = now()
        deposit.save()
        return Response({"message": "Deposit resolved successfully"})
