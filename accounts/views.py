from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password
from .models import User
import json
import logging

logger = logging.getLogger(__name__)

@csrf_exempt
def register(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Wrong method"}, status=405)

    try:
        data = json.loads(request.body)
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        # Check for missing fields
        if not username or not email or not password:
            return JsonResponse({"error": "All fields are required"}, status=400)

        # Validate email format
        try:
            validate_email(email)
        except ValidationError:
            return JsonResponse({"error": "Invalid email format"}, status=400)

        # Check for existing user
        if User.objects.filter(username=username).exists() or User.objects.filter(email=email).exists():
            return JsonResponse({"error": "User already exists"}, status=409)

        # Create and save user
        user = User(username=username, email=email, password=make_password(password))
        user.save()

        return JsonResponse({
            "message": "User has been created successfully",
            "status": True
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format"}, status=400)

    except Exception as e:
        logger.error(f"Registration error: {e}")
        return JsonResponse({"error": "Something went wrong. Please try again later."}, status=500)