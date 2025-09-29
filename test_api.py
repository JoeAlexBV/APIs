#!/usr/bin/env python
"""
API testing script
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def test_api():
    """Test the API endpoints"""
    print("Testing Django API Demo...")
    
    # Test 1: User Registration
    print("\n1. Testing user registration...")
    register_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123",
        "password_confirm": "testpass123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register/", json=register_data)
        if response.status_code == 201:
            print("✅ User registration successful")
            token = response.json().get('token')
        else:
            print(f"❌ Registration failed: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure it's running on localhost:8000")
        return
    
    # Test 2: User Login
    print("\n2. Testing user login...")
    login_data = {
        "email": "test@example.com",
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login/", json=login_data)
    if response.status_code == 200:
        print("✅ User login successful")
        token = response.json().get('token')
    else:
        print(f"❌ Login failed: {response.status_code}")
        return
    
    headers = {"Authorization": f"Token {token}"}
    
    # Test 3: Get User Profile
    print("\n3. Testing get user profile...")
    response = requests.get(f"{BASE_URL}/auth/profile/", headers=headers)
    if response.status_code == 200:
        print("✅ Get user profile successful")
    else:
        print(f"❌ Get profile failed: {response.status_code}")
    
    # Test 4: Get Products
    print("\n4. Testing get products...")
    response = requests.get(f"{BASE_URL}/products/", headers=headers)
    if response.status_code == 200:
        products = response.json()
        print(f"✅ Get products successful - Found {len(products.get('results', []))} products")
    else:
        print(f"❌ Get products failed: {response.status_code}")
    
    # Test 5: Product Search
    print("\n5. Testing product search...")
    search_data = {
        "query": "smartphone",
        "in_stock_only": True
    }
    response = requests.post(f"{BASE_URL}/products/search/", json=search_data, headers=headers)
    if response.status_code == 200:
        print("✅ Product search successful")
    else:
        print(f"❌ Product search failed: {response.status_code}")
    
    # Test 6: Get Categories
    print("\n6. Testing get categories...")
    response = requests.get(f"{BASE_URL}/products/categories/", headers=headers)
    if response.status_code == 200:
        categories = response.json()
        print(f"✅ Get categories successful - Found {len(categories)} categories")
    else:
        print(f"❌ Get categories failed: {response.status_code}")
    
    # Test 7: Get Cart
    print("\n7. Testing get cart...")
    response = requests.get(f"{BASE_URL}/orders/cart/", headers=headers)
    if response.status_code == 200:
        print("✅ Get cart successful")
    else:
        print(f"❌ Get cart failed: {response.status_code}")
    
    # Test 8: Get User Stats
    print("\n8. Testing get user stats...")
    response = requests.get(f"{BASE_URL}/auth/stats/", headers=headers)
    if response.status_code == 200:
        stats = response.json()
        print("✅ Get user stats successful")
        print(f"   - Total orders: {stats.get('total_orders', 0)}")
        print(f"   - Total uploads: {stats.get('total_uploads', 0)}")
    else:
        print(f"❌ Get user stats failed: {response.status_code}")
    
    # Test 9: Get File Stats
    print("\n9. Testing get file stats...")
    response = requests.get(f"{BASE_URL}/files/stats/", headers=headers)
    if response.status_code == 200:
        print("✅ Get file stats successful")
    else:
        print(f"❌ Get file stats failed: {response.status_code}")
    
    # Test 10: Get WebSocket Stats
    print("\n10. Testing get WebSocket stats...")
    response = requests.get(f"{BASE_URL}/ws/stats/", headers=headers)
    if response.status_code == 200:
        print("✅ Get WebSocket stats successful")
    else:
        print(f"❌ Get WebSocket stats failed: {response.status_code}")
    
    print("\n🎉 API testing completed!")
    print("\nYou can now:")
    print("- Visit http://localhost:8000/api/docs/ for API documentation")
    print("- Visit http://localhost:8000/admin/ for admin interface")
    print("- Test WebSocket connections at ws://localhost:8000/ws/")

if __name__ == "__main__":
    test_api()
