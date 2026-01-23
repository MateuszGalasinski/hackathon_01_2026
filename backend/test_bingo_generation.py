#!/usr/bin/env python3
"""
Test script for bingo card generation endpoint.

Usage:
    python test_bingo_generation.py
"""
import requests
import json
import sys
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
ENDPOINT = f"{BASE_URL}/api/bingo/generate"

# Test request data
test_request = {
    "user_id": "gym_bro_001",
    "month": datetime.now().strftime("%Y-%m"),  # Current month in YYYY-MM format
    "card_size": 5,
    "user_profile": {
        "fitness_level": "INTERMEDIATE",
        "goals": ["cardio", "strength", "flexibility"],
        "preferences": ["running", "weight training", "yoga"],
        "constraints": []
    }
}


def test_bingo_generation():
    """Test the bingo card generation endpoint"""
    print("=" * 60)
    print("Testing Bingo Card Generation")
    print("=" * 60)
    print(f"\nEndpoint: {ENDPOINT}")
    print(f"Request: {json.dumps(test_request, indent=2)}")
    print("\n" + "-" * 60)
    
    try:
        print("Sending request...")
        response = requests.post(
            ENDPOINT,
            json=test_request,
            headers={"Content-Type": "application/json"},
            timeout=120  # 2 minute timeout for LLM generation
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print("-" * 60)
        
        if response.status_code == 200:
            card = response.json()
            print("\n✅ SUCCESS! Generated Bingo Card:")
            print(f"\nCard ID: {card.get('card_id', 'N/A')}")
            print(f"User ID: {card.get('user_id')}")
            print(f"Month: {card.get('month')}")
            print(f"Total Points: {card.get('total_points', 0)}")
            print(f"Created At: {card.get('created_at')}")
            print(f"Generated At: {card.get('generated_at', 'N/A')}")
            
            if card.get('summary'):
                print(f"\n📝 Summary ({len(card['summary'])} chars):")
                print(f"   {card['summary']}")
            
            if card.get('generation_metadata'):
                metadata = card['generation_metadata']
                print(f"\n🔧 Generation Metadata:")
                print(f"   Model: {metadata.get('model', 'N/A')}")
                print(f"   Temperature: {metadata.get('temperature', 'N/A')}")
                if 'generation_time_seconds' in metadata:
                    print(f"   Generation Time: {metadata['generation_time_seconds']:.2f}s")
            
            squares = card.get('squares', [])
            print(f"\n📋 Tasks ({len(squares)} total):")
            print("-" * 60)
            
            for i, square in enumerate(squares[:5], 1):  # Show first 5 tasks
                print(f"\n{i}. Square {square.get('square_id')}")
                print(f"   Task: {square.get('task', 'N/A')}")
                print(f"   Clue: {square.get('clue', 'N/A')}")
                print(f"   Points: {square.get('points', 0)}")
                print(f"   Visibility: {square.get('visibility', 'N/A')}")
                if square.get('completion_criteria'):
                    criteria = square['completion_criteria']
                    print(f"   Completion Criteria: {criteria[:100]}..." if len(criteria) > 100 else f"   Completion Criteria: {criteria}")
            
            if len(squares) > 5:
                print(f"\n   ... and {len(squares) - 5} more tasks")
            
            print("\n" + "=" * 60)
            print("✅ Test completed successfully!")
            print("=" * 60)
            
            # Save full response to file for inspection
            output_file = f"bingo_card_{card.get('month', 'test')}.json"
            with open(output_file, 'w') as f:
                json.dump(card, f, indent=2, default=str)
            print(f"\n💾 Full response saved to: {output_file}")
            
            return True
        else:
            print(f"\n❌ ERROR: Request failed")
            print(f"Response: {response.text}")
            try:
                error_detail = response.json()
                print(f"Error Detail: {json.dumps(error_detail, indent=2)}")
            except:
                pass
            return False
            
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to server")
        print(f"   Make sure the server is running at {BASE_URL}")
        print("   Start it with: cd backend && uvicorn app.main:app --reload")
        return False
    except requests.exceptions.Timeout:
        print("\n❌ ERROR: Request timed out")
        print("   The LLM generation is taking longer than expected")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_with_different_profiles():
    """Test with different user profiles"""
    profiles = [
        {
            "name": "Beginner Cardio Focus",
            "user_profile": {
                "fitness_level": "BEGINNER",
                "goals": ["weight loss", "improve cardiovascular health"],
                "preferences": ["walking", "cycling"],
                "constraints": ["knee issues - avoid high impact", "gym access limited"]
            }
        },
        {
            "name": "Advanced Strength Focus",
            "user_profile": {
                "fitness_level": "ADVANCED",
                "goals": ["muscle building", "strength gains"],
                "preferences": ["weight lifting", "bodyweight exercises"],
                "constraints": ["full gym access"]
            }
        },
        {
            "name": "Intermediate Mixed",
            "user_profile": {
                "fitness_level": "INTERMEDIATE",
                "goals": ["general fitness", "endurance"],
                "preferences": ["yoga", "running", "weight training"],
                "constraints": ["home workouts preferred"]
            }
        }
    ]
    
    print("\n" + "=" * 60)
    print("Testing with Different User Profiles")
    print("=" * 60)
    
    for profile in profiles:
        print(f"\n🧪 Testing: {profile['name']}")
        print("-" * 60)
        
        request = {
            "user_id": "test_user",
            "month": datetime.now().strftime("%Y-%m"),
            "card_size": 5,
            "user_profile": profile["user_profile"]
        }
        
        try:
            response = requests.post(
                ENDPOINT,
                json=request,
                headers={"Content-Type": "application/json"},
                timeout=120
            )
            
            if response.status_code == 200:
                card = response.json()
                print(f"✅ Success! Generated {len(card.get('squares', []))} tasks")
                print(f"   Summary length: {len(card.get('summary', ''))} chars")
            else:
                print(f"❌ Failed with status {response.status_code}")
                print(f"   {response.text[:200]}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    print("\n🚀 Bingo Card Generation Test Script")
    print("=" * 60)
    
    # Check if server is running
    try:
        health_check = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if health_check.status_code == 200:
            print("✅ Server is running")
        else:
            print("⚠️  Server responded but health check failed")
    except Exception as e:
        print(f"Error: {e}")
        print("❌ Server is not running or not accessible")
        print(f"   Please start the server: cd backend && uvicorn app.main:app --reload")
        sys.exit(1)
    
    # Run main test
    success = test_bingo_generation()
    
    # Optionally test with different profiles
    if len(sys.argv) > 1 and sys.argv[1] == "--all-profiles":
        test_with_different_profiles()
    
    sys.exit(0 if success else 1)
