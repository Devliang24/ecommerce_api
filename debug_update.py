#!/usr/bin/env python3
import asyncio
import sys
sys.path.insert(0, '/opt/demo_api')

from app.db.session import async_session_factory
from app.models.review import Review
from sqlalchemy import select

async def test_update():
    async with async_session_factory() as db:
        # 获取一个存在的评论
        result = await db.execute(select(Review).limit(1))
        review = result.scalar_one_or_none()
        
        if review:
            print(f"Found review ID: {review.id}")
            print(f"Original rating: {review.rating}")
            print(f"Original comment: {review.comment}")
            
            # 尝试更新
            review.rating = 3
            review.comment = "Debug test update"
            
            try:
                await db.commit()
                await db.refresh(review)
                print("Update successful!")
                print(f"New rating: {review.rating}")
                print(f"New comment: {review.comment}")
            except Exception as e:
                print(f"Update failed: {e}")
                await db.rollback()
        else:
            print("No reviews found")

if __name__ == "__main__":
    asyncio.run(test_update())