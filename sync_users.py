#!/usr/bin/env python
"""
Script to sync all NguoiDung records with Django User model
This ensures every customer/admin in NguoiDung table has a corresponding Django User
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tour_planner.settings')
django.setup()

from django.contrib.auth.models import User
from quanlytour.models import NguoiDung


def sync_all_users():
    """
    Sync all NguoiDung records with Django User model
    """
    print("Starting user synchronization...")
    
    nguoi_dung_list = NguoiDung.objects.all()
    created_count = 0
    updated_count = 0
    
    for nguoi_dung in nguoi_dung_list:
        # Get or create corresponding Django User
        django_user, created = User.objects.get_or_create(
            username=nguoi_dung.email,
            defaults={
                'email': nguoi_dung.email,
                'first_name': nguoi_dung.ho_va_ten,
                'is_staff': True if nguoi_dung.vai_tro == 'admin' else False,
                'is_superuser': True if nguoi_dung.vai_tro == 'admin' else False,
                'is_active': True
            }
        )
        
        if created:
            created_count += 1
            print(f"✓ Created Django User for: {nguoi_dung.ho_va_ten} ({nguoi_dung.email}) - {nguoi_dung.vai_tro}")
        else:
            # Update existing user info if needed
            updated = False
            if django_user.email != nguoi_dung.email:
                django_user.email = nguoi_dung.email
                updated = True
            if django_user.first_name != nguoi_dung.ho_va_ten:
                django_user.first_name = nguoi_dung.ho_va_ten
                updated = True
            if django_user.is_staff != (nguoi_dung.vai_tro == 'admin'):
                django_user.is_staff = (nguoi_dung.vai_tro == 'admin')
                updated = True
            if django_user.is_superuser != (nguoi_dung.vai_tro == 'admin'):
                django_user.is_superuser = (nguoi_dung.vai_tro == 'admin')
                updated = True
                
            if updated:
                django_user.save()
                updated_count += 1
                print(f"✓ Updated Django User for: {nguoi_dung.ho_va_ten} ({nguoi_dung.email}) - {nguoi_dung.vai_tro}")
            else:
                print(f"- Already exists: {nguoi_dung.ho_va_ten} ({nguoi_dung.email}) - {nguoi_dung.vai_tro}")
    
    print(f"\nSynchronization completed!")
    print(f"- Created: {created_count} new Django Users")
    print(f"- Updated: {updated_count} existing Django Users")
    print(f"- Total NguoiDung records: {nguoi_dung_list.count()}")
    
    # Show all Django Users now
    print(f"\nAll Django Users:")
    for user in User.objects.all().order_by('username'):
        print(f"- {user.username} | {user.first_name} | Staff: {user.is_staff} | Superuser: {user.is_superuser}")


if __name__ == "__main__":
    sync_all_users()