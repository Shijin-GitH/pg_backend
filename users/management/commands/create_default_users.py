from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Create default admin and tenant users"

    def handle(self, *args, **options):
        User = get_user_model()

        admin_email = "admin@gmail.com"
        tenant_email = "tenant@gmail.com"
        password = "12345678"

        # Create or update admin user
        admin_user, created_admin = User.objects.get_or_create(
            username=admin_email,
            defaults={
                "email": admin_email,
                "role": "ADMIN",
                "phone": "0000000000",
                "is_staff": True,
                "is_superuser": True,
            },
        )

        if not created_admin:
            admin_user.email = admin_email
            admin_user.role = "ADMIN"
            admin_user.phone = admin_user.phone or "0000000000"
            admin_user.is_staff = True
            admin_user.is_superuser = True

        admin_user.set_password(password)
        admin_user.save()

        # Create or update tenant user
        tenant_user, created_tenant = User.objects.get_or_create(
            username=tenant_email,
            defaults={
                "email": tenant_email,
                "role": "USER",
                "phone": "0000000000",
            },
        )

        if not created_tenant:
            tenant_user.email = tenant_email
            tenant_user.role = "USER"
            tenant_user.phone = tenant_user.phone or "0000000000"

        tenant_user.set_password(password)
        tenant_user.save()

        self.stdout.write(self.style.SUCCESS("Default admin and tenant users created/updated."))
