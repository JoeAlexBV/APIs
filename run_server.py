#!/usr/bin/env python
"""
Development server runner script
"""
import os
import sys
import django
from django.core.management import execute_from_command_line

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "api_demo.settings")
    django.setup()
    
    # Run migrations
    print("Running migrations...")
    execute_from_command_line(["manage.py", "migrate"])
    
    # Create sample data if needed
    if len(sys.argv) > 1 and sys.argv[1] == "--with-data":
        print("Creating sample data...")
        execute_from_command_line(["manage.py", "create_sample_data"])
    
    # Start the development server
    print("Starting development server...")
    execute_from_command_line(["manage.py", "runserver", "0.0.0.0:8000"])
