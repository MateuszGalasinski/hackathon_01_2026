#!/usr/bin/env python3
"""
Script to ensure a bingo card exists for the current user and month.

This script calls the bingo card endpoint which will automatically
get an existing card or create a new mocked 2x2 card if one doesn't exist.

Usage:
    python ensure_bingo_card.py                    # Get/create card for current month
    python ensure_bingo_card.py --month 2026-02    # Get/create card for specific month
    python ensure_bingo_card.py --force            # Force create new card (delete existing first)
"""
import requests
import json
import sys
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
USER_ID = "gym_bro_001"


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


def get_or_create_bingo_card(month: str = None, force_new: bool = False):
    """Get or create a bingo card for the specified month"""
    if month is None:
        month = datetime.now().strftime("%Y-%m")
    
    print("=" * 60)
    print("Ensuring Bingo Card Exists")
    print("=" * 60)
    print(f"\nUser ID: {USER_ID}")
    print(f"Month: {month}")
    
    if force_new:
        print("\n⚠️  Force mode: Will delete existing card if found")
    
    endpoint = f"{BASE_URL}/api/users/{USER_ID}/bingo/{month}"
    print(f"Endpoint: {endpoint}")
    print("-" * 60)
    
    try:
        # If force_new, we'd need to delete first, but the endpoint doesn't support that
        # So we'll just call GET which will create if it doesn't exist
        print("\nSending GET request...")
        response = requests.get(endpoint, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        print("-" * 60)
        
        if response.status_code == 200:
            card = response.json()
            
            # The endpoint automatically creates a card if it doesn't exist
            # We can't definitively tell if it was just created, but we got a card
            print("\n✅ BINGO CARD READY!")
            print("   (Card was retrieved or created automatically)")
            
            print(f"\n📋 Card Details:")
            print(f"   Card ID: {card.get('card_id', 'N/A')}")
            print(f"   User ID: {card.get('user_id', 'N/A')}")
            print(f"   Month: {card.get('month', 'N/A')}")
            print(f"   Total Points: {card.get('total_points', 0)}")
            print(f"   Created At: {card.get('created_at', 'N/A')}")
            
            if card.get('generated_at'):
                print(f"   Generated At: {card.get('generated_at', 'N/A')}")
            
            squares = card.get('squares', [])
            print(f"\n📊 Tasks: {len(squares)} total")
            
            completed_count = sum(1 for s in squares if s.get('is_completed', False))
            print(f"   Completed: {completed_count}/{len(squares)}")
            
            print(f"\n📝 Task Details:")
            for i, square in enumerate(squares, 1):
                status = "✅" if square.get('is_completed', False) else "⭕"
                print(f"\n   {i}. Square {square.get('square_id', 'N/A')} {status}")
                print(f"      Task: {square.get('task', 'N/A')}")
                print(f"      Clue: {square.get('clue', 'N/A')}")
                print(f"      Points: {square.get('points', 0)}")
                print(f"      Visibility: {square.get('visibility', 'N/A')}")
                if square.get('is_completed') and square.get('completed_at'):
                    print(f"      Completed At: {square.get('completed_at')}")
            
            if card.get('summary'):
                print(f"\n📄 Summary:")
                print(f"   {card.get('summary')}")
            
            print("\n" + "=" * 60)
            print("✅ Bingo card is ready for activity submissions!")
            print("=" * 60)
            
            # Save card to file for reference
            output_file = f"bingo_card_{month}.json"
            with open(output_file, 'w') as f:
                json.dump(card, f, indent=2, default=str)
            print(f"\n💾 Card saved to: {output_file}")
            
            return True, card
        elif response.status_code == 404:
            print(f"\n❌ ERROR: User not found or card could not be created")
            print(f"Response: {response.text}")
            return False, None
        else:
            print(f"\n❌ ERROR: Request failed")
            print(f"Response: {response.text}")
            try:
                error_detail = response.json()
                print(f"Error Detail: {json.dumps(error_detail, indent=2)}")
            except:
                pass
            return False, None
            
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to server")
        print(f"   Make sure the server is running at {BASE_URL}")
        return False, None
    except requests.exceptions.Timeout:
        print("\n❌ ERROR: Request timed out")
        return False, None
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False, None


def main():
    """Main function"""
    print("\n🚀 Ensure Bingo Card Script")
    print("=" * 60)
    
    # Check server
    if not check_server():
        sys.exit(1)
    
    # Parse command line arguments
    month = None
    force_new = False
    
    if "--month" in sys.argv:
        idx = sys.argv.index("--month")
        if idx + 1 < len(sys.argv):
            month = sys.argv[idx + 1]
            # Validate month format
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                print(f"❌ ERROR: Invalid month format: {month}")
                print("   Month must be in format YYYY-MM (e.g., 2026-01)")
                sys.exit(1)
        else:
            print("❌ ERROR: --month requires a value (format: YYYY-MM)")
            sys.exit(1)
    
    if "--force" in sys.argv:
        force_new = True
        print("⚠️  Force mode enabled (note: endpoint doesn't support deletion, will just get/create)")
    
    # Get or create bingo card
    success, card = get_or_create_bingo_card(month=month, force_new=force_new)
    
    if success:
        print("\n✅ Script completed successfully!")
        print(f"\n💡 You can now test activity submission with:")
        print(f"   python test_activity_submission.py")
        sys.exit(0)
    else:
        print("\n❌ Script failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
