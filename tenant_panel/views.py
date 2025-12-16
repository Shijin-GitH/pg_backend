from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils.timezone import now

from .permissions import IsTenantUser
from bookings.models import Booking
from payments.models import RentPayment, Deposit

class TenantDashboardView(APIView):
    permission_classes = [IsTenantUser]

    def get(self, request):
        booking = Booking.objects.filter(
            user=request.user,
            booking_status='ACTIVE'
        ).select_related('room').first()

        if not booking:
            return Response({"message": "No active booking"})

        current_month = now().strftime('%Y-%m')

        rent_payment = RentPayment.objects.filter(
            user=request.user,
            payment_month=current_month
        ).first()

        deposit = Deposit.objects.filter(
            booking=booking
        ).first()

        return Response({
            "room": booking.room.room_number,
            "rentAmount": booking.room.rent_amount,
            "rentStatus": rent_payment.payment_status if rent_payment else "DUE",
            "depositAmount": deposit.amount if deposit else 0,
            "depositStatus": deposit.status if deposit else None
        })

class TenantPaymentHistoryView(APIView):
    permission_classes = [IsTenantUser]

    def get(self, request):
        payments = RentPayment.objects.filter(
            user=request.user
        ).order_by('-payment_month')

        return Response([
            {
                "month": p.payment_month,
                "amount": p.amount,
                "status": p.payment_status,
                "date": p.payment_date
            }
            for p in payments
        ])

from complaints.models import Complaint

class TenantComplaintListView(APIView):
    permission_classes = [IsTenantUser]

    def get(self, request):
        complaints = Complaint.objects.filter(
            user=request.user
        ).order_by('-created_at')

        return Response([
            {
                "id": c.id,
                "subject": c.subject,
                "status": c.status,
                "createdAt": c.created_at
            }
            for c in complaints
        ])

class TenantBookingView(APIView):
    permission_classes = [IsTenantUser]

    def get(self, request):
        booking = Booking.objects.filter(
            user=request.user
        ).select_related('room').first()

        if not booking:
            return Response({"message": "No booking found"})

        return Response({
            "room": booking.room.room_number,
            "roomType": booking.room.room_type,
            "checkIn": booking.check_in_date,
            "checkOut": booking.check_out_date,
            "status": booking.booking_status,
            "deposit": booking.room.deposit_amount
        })
