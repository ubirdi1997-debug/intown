#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Intowns PWA
Tests all endpoints including authentication, categories, products, bookings, and admin features
"""

import requests
import sys
import json
from datetime import datetime
import time

class IntownsAPITester:
    def __init__(self, base_url="https://homewellness-2.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        self.categories = []
        self.products = []
        self.booking_id = None

    def log_result(self, test_name, success, details="", response_data=None):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {test_name} - PASSED")
        else:
            print(f"❌ {test_name} - FAILED: {details}")
        
        self.test_results.append({
            'test': test_name,
            'success': success,
            'details': details,
            'response_data': response_data
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=test_headers, timeout=10)

            print(f"   Status: {response.status_code}")
            
            success = response.status_code == expected_status
            response_data = None
            
            try:
                response_data = response.json()
                if success:
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
            except:
                if success:
                    print(f"   Response: {response.text[:200]}...")

            if success:
                self.log_result(name, True, response_data=response_data)
                return True, response_data
            else:
                error_msg = f"Expected {expected_status}, got {response.status_code}"
                if response_data:
                    error_msg += f" - {response_data}"
                self.log_result(name, False, error_msg)
                return False, response_data

        except Exception as e:
            error_msg = f"Request failed: {str(e)}"
            print(f"   Error: {error_msg}")
            self.log_result(name, False, error_msg)
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )
        return success

    def test_get_categories(self):
        """Test fetching categories"""
        success, response = self.run_test(
            "Get Categories",
            "GET", 
            "categories",
            200
        )
        if success and response:
            self.categories = response
            print(f"   Found {len(self.categories)} categories")
        return success

    def test_get_products(self):
        """Test fetching products"""
        success, response = self.run_test(
            "Get All Products",
            "GET",
            "products", 
            200
        )
        if success and response:
            self.products = response
            print(f"   Found {len(self.products)} products")
        return success

    def test_get_products_by_category(self):
        """Test fetching products by category"""
        if not self.categories:
            self.log_result("Get Products by Category", False, "No categories available")
            return False
            
        category_id = self.categories[0]['id']
        success, response = self.run_test(
            "Get Products by Category",
            "GET",
            f"products?category_id={category_id}",
            200
        )
        return success

    def test_get_products_by_type(self):
        """Test filtering products by type"""
        success1, _ = self.run_test(
            "Get Products (type=product)",
            "GET",
            "products?type=product",
            200
        )
        
        success2, _ = self.run_test(
            "Get Products (type=package)",
            "GET", 
            "products?type=package",
            200
        )
        
        return success1 and success2

    def test_get_single_product(self):
        """Test fetching a single product"""
        if not self.products:
            self.log_result("Get Single Product", False, "No products available")
            return False
            
        product_id = self.products[0]['id']
        success, response = self.run_test(
            "Get Single Product",
            "GET",
            f"products/{product_id}",
            200
        )
        return success

    def test_create_order_without_auth(self):
        """Test creating order without authentication (should fail)"""
        if not self.products:
            self.log_result("Create Order (No Auth)", False, "No products available")
            return False
            
        # Temporarily remove token
        temp_token = self.token
        self.token = None
        
        success, _ = self.run_test(
            "Create Order (No Auth)",
            "POST",
            "orders/create",
            401,  # Should fail with 401
            data={
                "product_id": self.products[0]['id'],
                "address": "Test Address, Mumbai"
            }
        )
        
        # Restore token
        self.token = temp_token
        return success

    def test_get_bookings_without_auth(self):
        """Test getting bookings without authentication (should fail)"""
        # Temporarily remove token
        temp_token = self.token
        self.token = None
        
        success, _ = self.run_test(
            "Get Bookings (No Auth)",
            "GET",
            "bookings",
            401  # Should fail with 401
        )
        
        # Restore token
        self.token = temp_token
        return success

    def test_admin_stats_without_auth(self):
        """Test admin stats without authentication (should fail)"""
        # Temporarily remove token
        temp_token = self.token
        self.token = None
        
        success, _ = self.run_test(
            "Admin Stats (No Auth)",
            "GET",
            "admin/stats",
            401  # Should fail with 401
        )
        
        # Restore token
        self.token = temp_token
        return success

    def test_get_professionals(self):
        """Test getting professionals list"""
        success, response = self.run_test(
            "Get Professionals",
            "GET",
            "professionals",
            200
        )
        return success

    def print_summary(self):
        """Print test summary"""
        print(f"\n" + "="*60)
        print(f"📊 TEST SUMMARY")
        print(f"="*60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        if self.tests_run - self.tests_passed > 0:
            print(f"\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"   • {result['test']}: {result['details']}")
        
        print(f"\n✅ PASSED TESTS:")
        for result in self.test_results:
            if result['success']:
                print(f"   • {result['test']}")

def main():
    print("🚀 Starting Intowns API Testing...")
    print("="*60)
    
    tester = IntownsAPITester()
    
    # Test basic endpoints (no auth required)
    print("\n📋 TESTING PUBLIC ENDPOINTS")
    print("-" * 40)
    tester.test_root_endpoint()
    tester.test_get_categories()
    tester.test_get_products()
    tester.test_get_products_by_category()
    tester.test_get_products_by_type()
    tester.test_get_single_product()
    tester.test_get_professionals()
    
    # Test authentication required endpoints (should fail without auth)
    print("\n🔒 TESTING AUTHENTICATION REQUIREMENTS")
    print("-" * 40)
    tester.test_create_order_without_auth()
    tester.test_get_bookings_without_auth()
    tester.test_admin_stats_without_auth()
    
    # Print final summary
    tester.print_summary()
    
    # Return exit code based on results
    if tester.tests_passed == tester.tests_run:
        print(f"\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  Some tests failed. Check the details above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())