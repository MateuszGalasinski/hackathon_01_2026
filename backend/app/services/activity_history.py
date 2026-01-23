from typing import List, Optional
from datetime import datetime
from app.core.database import get_database
from app.domain.models import ActivitySubmission


class ActivityHistoryService:
    """Service for managing activity history storage and retrieval"""
    
    async def save_activity(self, activity: ActivitySubmission) -> ActivitySubmission:
        """Save activity to database"""
        db = get_database()
        
        # Convert to dict for MongoDB
        activity_dict = activity.model_dump(exclude={"activity_id"}, mode='python')
        
        # Insert into activities collection
        result = await db.activities.insert_one(activity_dict)
        activity.activity_id = str(result.inserted_id)
        
        return activity
    
    async def get_user_activities(
        self, 
        user_id: str, 
        limit: int = 50, 
        offset: int = 0,
        month: Optional[str] = None
    ) -> tuple[List[ActivitySubmission], int]:
        """Get user's activity history with pagination
        
        Args:
            user_id: User ID to retrieve activities for
            limit: Maximum number of activities to return (default 50, max 100)
            offset: Number of activities to skip (default 0)
            month: Optional month filter (format: "YYYY-MM")
        
        Returns:
            Tuple of (list of activities, total count)
        """
        db = get_database()
        
        # Validate limit
        limit = min(limit, 100)
        
        # Build query
        query = {"user_id": user_id}
        if month:
            # Filter by month: activities where activity_date falls in the specified month
            # activity_date is stored as datetime with time 00:00:00
            year, month_num = month.split("-")
            start_date = datetime(int(year), int(month_num), 1)
            if int(month_num) == 12:
                end_date = datetime(int(year) + 1, 1, 1)
            else:
                end_date = datetime(int(year), int(month_num) + 1, 1)
            
            query["activity_date"] = {
                "$gte": start_date,
                "$lt": end_date
            }
        
        # Get total count
        total = await db.activities.count_documents(query)
        
        # Get activities sorted by date (newest first)
        cursor = db.activities.find(query).sort("activity_date", -1).skip(offset).limit(limit)
        
        activities = []
        async for doc in cursor:
            # Convert MongoDB document to ActivitySubmission
            # Handle datetime conversion
            if "activity_date" in doc and doc["activity_date"]:
                if isinstance(doc["activity_date"], str):
                    doc["activity_date"] = datetime.fromisoformat(doc["activity_date"])
            if "submitted_at" in doc and doc["submitted_at"]:
                if isinstance(doc["submitted_at"], str):
                    doc["submitted_at"] = datetime.fromisoformat(doc["submitted_at"])
            
            # Convert verification_results
            if "verification_results" in doc:
                from app.domain.models import TaskVerificationResult
                verification_results = []
                for vr in doc.get("verification_results", []):
                    verification_results.append(TaskVerificationResult(**vr))
                doc["verification_results"] = verification_results
            
            activities.append(ActivitySubmission(**doc))
        
        return activities, total
    
    async def ensure_indexes(self):
        """Create database indexes for activities collection"""
        db = get_database()
        
        # Create indexes
        await db.activities.create_index("user_id")
        await db.activities.create_index("activity_date")
        await db.activities.create_index([("user_id", 1), ("activity_date", -1)])
