#!/usr/bin/env python3
"""
Test script for activity submission endpoints.

Usage:
    python test_activity_submission.py                    # Run basic tests
    python test_activity_submission.py --all              # Run all test scenarios
    python test_activity_submission.py --history          # Test activity history retrieval
"""
import requests
import json
import sys
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
USER_ID = "gym_bro_001"
SUBMIT_ENDPOINT = f"{BASE_URL}/api/users/{USER_ID}/activities"
HISTORY_ENDPOINT = f"{BASE_URL}/api/users/{USER_ID}/activities"

# Test activity descriptions
test_activities = [
    "I ran 5km today",
    "I did 3 sets of 10 pull-ups and then ran 5km",
    "I ran 4km today",  # Close match scenario
    "I did 20 minutes of stretching",  # No match scenario
    "Completed a full body workout with squats, deadlifts, and bench press",
    "Went for a 10km run in the park",
    "Did yoga for 30 minutes",
]


def check_server():
    """Check if server is running"""
    try:
        health_check = requests.get(f"{BASE_URL}/api/healthcheck", timeout=5)
        if health_check.status_code == 200:
            print("✅ Server is running")
            return True
        else:
            print("⚠️  Server responded but health check failed")
            return False
    except Exception as e:
        print(f"❌ Server is not running or not accessible: {e}")
        print(f"   Please start the server: cd backend && uvicorn app.main:app --reload")
        return False


def check_bingo_card_exists():
    """Check if user has a bingo card for current month"""
    try:
        current_month = datetime.now().strftime("%Y-%m")
        card_endpoint = f"{BASE_URL}/api/users/{USER_ID}/bingo/{current_month}"
        response = requests.get(card_endpoint, timeout=5)
        
        if response.status_code == 200:
            card = response.json()
            print(f"✅ Bingo card found for {current_month}")
            print(f"   Card ID: {card.get('card_id', 'N/A')}")
            print(f"   Tasks: {len(card.get('squares', []))}")
            return True
        else:
            print(f"⚠️  No bingo card found for {current_month}")
            print(f"   Status: {response.status_code}")
            print(f"   You may need to generate a bingo card first")
            return False
    except Exception as e:
        print(f"⚠️  Could not check bingo card: {e}")
        return False


def test_activity_submission(description: str, test_name: str = None):
    """Test submitting a single activity"""
    if test_name:
        print(f"\n🧪 Test: {test_name}")
    else:
        print(f"\n🧪 Submitting activity...")
    
    print(f"   Description: {description[:60]}{'...' if len(description) > 60 else ''}")
    print("-" * 60)
    
    try:
        start_time = time.time()
        response = requests.post(
            SUBMIT_ENDPOINT,
            json={"description": description},
            headers={"Content-Type": "application/json"},
            timeout=1000
        )
        elapsed_time = time.time() - start_time
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Response Time: {elapsed_time:.2f}s")
        
        if response.status_code == 200:
            activity = response.json()
            print(f"\n   ✅ SUCCESS!")
            print(f"   Activity ID: {activity.get('activity_id', 'N/A')}")
            print(f"   Activity Date: {activity.get('activity_date', 'N/A')}")
            print(f"   Submitted At: {activity.get('submitted_at', 'N/A')}")
            print(f"   Completed Tasks: {activity.get('completed_tasks', [])}")
            print(f"   Points Earned: {activity.get('points_earned', 0)}")
            
            verification_results = activity.get('verification_results', [])
            print(f"\n   📋 Verification Results ({len(verification_results)} tasks checked):")
            
            completed_count = sum(1 for r in verification_results if r.get('is_completed'))
            close_match_count = sum(1 for r in verification_results if r.get('precise_clue'))
            
            print(f"   - Completed: {completed_count}")
            print(f"   - Close Matches: {close_match_count}")
            print(f"   - No Match: {len(verification_results) - completed_count - close_match_count}")
            
            # Show detailed results for first few tasks
            for i, result in enumerate(verification_results[:3], 1):
                print(f"\n   Task {i} (Square {result.get('square_id')}):")
                print(f"      Task: {result.get('task', 'N/A')}")
                print(f"      Completed: {'✅' if result.get('is_completed') else '❌'}")
                print(f"      Feedback: {result.get('feedback', 'N/A')[:80]}")
                if result.get('precise_clue'):
                    print(f"      Precise Clue: {result.get('precise_clue')[:80]}")
            
            if len(verification_results) > 3:
                print(f"\n   ... and {len(verification_results) - 3} more tasks")
            
            return True, activity
        else:
            print(f"\n   ❌ FAILED")
            try:
                error_detail = response.json()
                print(f"   Error: {error_detail.get('detail', response.text)}")
            except:
                print(f"   Error: {response.text}")
            return False, None
            
    except requests.exceptions.Timeout:
        print(f"\n   ❌ ERROR: Request timed out (>10s)")
        return False, None
    except Exception as e:
        print(f"\n   ❌ ERROR: {type(e).__name__}: {str(e)}")
        return False, None


def test_validation_errors():
    """Test input validation"""
    print("\n" + "=" * 60)
    print("Testing Input Validation")
    print("=" * 60)
    
    validation_tests = [
        {
            "name": "Empty description",
            "description": "",
            "expected_status": 422  # Validation error
        },
        {
            "name": "Whitespace only",
            "description": "   ",
            "expected_status": 422
        },
        {
            "name": "Too many words (>300)",
            "description": " ".join(["word"] * 301),
            "expected_status": 422
        }
    ]
    
    for test in validation_tests:
        print(f"\n🧪 Test: {test['name']}")
        print(f"   Description: {test['description'][:60] if test['description'] else '(empty)'}")
        
        try:
            response = requests.post(
                SUBMIT_ENDPOINT,
                json={"description": test['description']},
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            if response.status_code == test['expected_status']:
                print(f"   ✅ PASSED (got expected status {response.status_code})")
            else:
                print(f"   ❌ FAILED (expected {test['expected_status']}, got {response.status_code})")
                print(f"   Response: {response.text[:200]}")
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")


def test_activity_history(limit: int = 10, offset: int = 0, month: str = None):
    """Test retrieving activity history"""
    print("\n" + "=" * 60)
    print("Testing Activity History Retrieval")
    print("=" * 60)
    
    params = {"limit": limit, "offset": offset}
    if month:
        params["month"] = month
    
    print(f"\n   Endpoint: {HISTORY_ENDPOINT}")
    print(f"   Parameters: {params}")
    print("-" * 60)
    
    try:
        start_time = time.time()
        response = requests.get(
            HISTORY_ENDPOINT,
            params=params,
            timeout=10
        )
        elapsed_time = time.time() - start_time
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Response Time: {elapsed_time:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get('activities', [])
            total = data.get('total', 0)
            limit = data.get('limit', 0)
            offset = data.get('offset', 0)
            
            print(f"\n   ✅ SUCCESS!")
            print(f"   Total Activities: {total}")
            print(f"   Returned: {len(activities)} (limit: {limit}, offset: {offset})")
            
            if activities:
                print(f"\n   📋 Recent Activities:")
                for i, activity in enumerate(activities[:5], 1):
                    print(f"\n   {i}. Activity ID: {activity.get('activity_id', 'N/A')[:20]}")
                    print(f"      Date: {activity.get('activity_date', 'N/A')}")
                    print(f"      Description: {activity.get('description', 'N/A')[:60]}...")
                    print(f"      Completed Tasks: {activity.get('completed_tasks', [])}")
                    print(f"      Points Earned: {activity.get('points_earned', 0)}")
                
                if len(activities) > 5:
                    print(f"\n   ... and {len(activities) - 5} more activities")
            else:
                print(f"\n   ⚠️  No activities found")
            
            return True
        else:
            print(f"\n   ❌ FAILED")
            try:
                error_detail = response.json()
                print(f"   Error: {error_detail.get('detail', response.text)}")
            except:
                print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n   ❌ ERROR: {type(e).__name__}: {str(e)}")
        return False


def test_multiple_submissions():
    """Test submitting multiple activities"""
    print("\n" + "=" * 60)
    print("Testing Multiple Activity Submissions")
    print("=" * 60)
    
    results = []
    for i, activity_desc in enumerate(test_activities, 1):
        print(f"\n📝 Submission {i}/{len(test_activities)}")
        success, activity = test_activity_submission(activity_desc, f"Activity {i}")
        results.append((success, activity))
        
        # Small delay between submissions
        if i < len(test_activities):
            time.sleep(0.5)
    
    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    successful = sum(1 for success, _ in results if success)
    total_points = sum(activity.get('points_earned', 0) for _, activity in results if activity)
    
    print(f"\n   Successful Submissions: {successful}/{len(results)}")
    print(f"   Total Points Earned: {total_points}")
    print(f"   Average Points per Activity: {total_points/successful if successful > 0 else 0:.1f}")


def test_edge_cases():
    """Test edge cases"""
    print("\n" + "=" * 60)
    print("Testing Edge Cases")
    print("=" * 60)
    
    edge_cases = [
        {
            "name": "Very short description",
            "description": "Ran"
        },
        {
            "name": "Long description (near limit)",
            "description": " ".join(["word"] * 299)  # Just under 300 words
        },
        {
            "name": "Description with special characters",
            "description": "I ran 5km! Then did 3x10 pull-ups. It was great! 🏃‍♂️"
        },
        {
            "name": "Multiple activities in one description",
            "description": "Morning: 5km run. Afternoon: 3 sets of 10 pull-ups. Evening: 30 min yoga."
        }
    ]
    
    for test_case in edge_cases:
        success, _ = test_activity_submission(
            test_case['description'],
            test_case['name']
        )
        time.sleep(0.3)


def main():
    """Main test function"""
    print("\n🚀 Activity Submission Test Script")
    print("=" * 60)
    
    # Check server
    if not check_server():
        sys.exit(1)
    
    # Check bingo card
    if not check_bingo_card_exists():
        print("\n⚠️  Warning: No bingo card found. Some tests may fail.")
        print("   Generate a bingo card first or use the mocked card endpoint.")
    
    # Parse command line arguments
    test_all = "--all" in sys.argv
    test_history = "--history" in sys.argv or test_all
    test_validation = "--validation" in sys.argv or test_all
    test_edge = "--edge" in sys.argv or test_all
    
    # Run tests
    if test_validation:
        test_validation_errors()
    
    # Basic submission test
    print("\n" + "=" * 60)
    print("Basic Activity Submission Test")
    print("=" * 60)
    success, activity = test_activity_submission(
        test_activities[0],
        "Basic Submission"
    )
    
    if not success:
        print("\n❌ Basic test failed. Stopping.")
        sys.exit(1)
    
    # Wait a bit before next test
    time.sleep(1)
    
    # Test activity history
    if test_history:
        test_activity_history(limit=10)
    
    # Test multiple submissions
    if test_all:
        test_multiple_submissions()
    
    # Test edge cases
    if test_edge:
        test_edge_cases()
    
    # Final history check
    if test_history:
        print("\n" + "=" * 60)
        print("Final Activity History Check")
        print("=" * 60)
        test_activity_history(limit=20)
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
