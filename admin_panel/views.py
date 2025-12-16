from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils.timezone import now
from django.shortcuts import get_object_or_404

from .permissions import IsAdminUserRole
from bookings.models import Booking
from payments.models import RentPayment
from complaints.models import Complaint

from users.models import User
from bookings.models import Booking
from payments.models import Deposit
from rooms.models import Room

class AdminDashboardView(APIView):
    permission_classes = [IsAdminUserRole]

    def get(self, request):
        current_month = now().strftime('%Y-%m')

        total_tenants = Booking.objects.filter(
            booking_status='ACTIVE'
        ).values('user').distinct().count()

        paid_tenants = RentPayment.objects.filter(
            payment_month=current_month,
            payment_status='PAID'
        ).values('user').distinct().count()

        pending_complaints = Complaint.objects.filter(
            status='PENDING'
        ).count()

        return Response({
            "totalTenants": total_tenants,
            "paidTenants": paid_tenants,
            "unpaidTenants": total_tenants - paid_tenants,
            "complaints": pending_complaints
        })

class AdminTenantListView(APIView):
    permission_classes = [IsAdminUserRole]

    def get(self, request):
        tenants = User.objects.filter(role='USER')

        data = []
        for tenant in tenants:
            booking = Booking.objects.filter(
                user=tenant,
                booking_status='ACTIVE'
            ).first()

            deposit = Deposit.objects.filter(user=tenant).last()

            data.append({
                "id": tenant.id,
                "name": tenant.first_name,
                "email": tenant.email,
                "phone": tenant.phone,
                "bookingStatus": booking.booking_status if booking else "NONE",
                "room": booking.room.room_number if booking else None,
                "depositAmount": deposit.amount if deposit else 0,
                "depositStatus": deposit.status if deposit else None
            })

        return Response(data)

class AdminPaymentTrackingView(APIView):
    permission_classes = [IsAdminUserRole]

    def get(self, request):
        current_month = now().strftime('%Y-%m')

        paid = RentPayment.objects.filter(
            payment_month=current_month,
            payment_status='PAID'
        ).select_related('user')

        paid_users = paid.values_list('user_id', flat=True)

        unpaid_bookings = Booking.objects.filter(
            booking_status='ACTIVE'
        ).exclude(user_id__in=paid_users)

        return Response({
            "paid": [
                {
                    "tenant": p.user.first_name,
                    "amount": p.amount,
                    "room": p.booking.room.room_number
                } for p in paid
            ],
            "unpaid": [
                {
                    "tenant": b.user.first_name,
                    "room": b.room.room_number,
                    "rent": b.room.rent_amount
                } for b in unpaid_bookings
            ]
        })
        
class AdminCheckoutTenantView(APIView):
    permission_classes = [IsAdminUserRole]

    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, id=booking_id)

        # 1. Complete booking
        booking.booking_status = 'COMPLETED'
        booking.check_out_date = now().date()
        booking.save()

        # 2. Free room
        room = booking.room
        room.is_available = True
        room.save()

        # 3. Resolve deposit
        deposit = Deposit.objects.filter(booking=booking).first()
        if deposit:
            deposit.status = 'RESOLVED'
            deposit.resolved_date = now().date()
            deposit.save()

        return Response({
            "message": "Tenant checked out and deposit resolved successfully"
        })
        
class AdminAddTenantView(APIView):
    permission_classes = [IsAdminUserRole]

    def post(self, request):
        data = request.data

        # 1. Check if user already exists
        user = User.objects.filter(email=data['email']).first()

        if not user:
            # Create new user
            user = User.objects.create_user(
                username=data['email'],
                email=data['email'],
                password='temporary123',  # can be reset later
                role='USER',
                phone=data['phone'],
            )
            user.first_name = data['name']
            user.save()

        # 2. Ensure no active booking exists
        active_booking = Booking.objects.filter(
            user=user,
            booking_status='ACTIVE'
        ).exists()

        if active_booking:
            return Response(
                {"error": "Tenant already has an active booking"},
                status=400
            )

        # 3. Fetch room using provided room_id
        #    Accepts either the Room primary key or the room_number
        room_identifier = data['room_id']

        room = Room.objects.filter(id=room_identifier).first()
        if room is None:
            room = Room.objects.filter(room_number=str(room_identifier)).first()

        if room is None:
            return Response(
                {"error": "Room not found for given room_id"},
                status=404
            )

        if not room.is_available:
            return Response(
                {"error": "Room is not available"},
                status=400
            )

        # 4. Create booking
        booking = Booking.objects.create(
            user=user,
            room=room,
            check_in_date=data['check_in_date'],
            booking_status='ACTIVE'
        )

        # 5. Mark room unavailable
        room.is_available = False
        room.save()

        # 6. Create deposit entry
        Deposit.objects.create(
            booking=booking,
            user=user,
            amount=data['deposit_amount'],
            status='HELD',
            payment_date=now().date()
        )

        return Response({
            "message": "Tenant added successfully",
            "tenantId": user.id,
            "bookingId": booking.id
        })

class MakeUserAdminView(APIView):
    permission_classes = [IsAdminUserRole]

    def post(self, request):
        email = request.data.get('email')

        if not email:
            return Response(
                {"error": "Email is required"},
                status=400
            )

        user = get_object_or_404(User, email=email)

        if user.role == 'ADMIN':
            return Response(
                {"message": "User is already an admin"}
            )

        user.role = 'ADMIN'
        user.is_staff = True      # optional but recommended
        user.is_superuser = False # keep controlled access
        user.save()

        return Response({
            "message": f"{user.email} is now an admin"
        })