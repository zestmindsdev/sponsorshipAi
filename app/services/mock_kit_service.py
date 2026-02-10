"""
Mock Kit.com Service - Email Sending Without Real API
Perfect for testing the full workflow
"""
import asyncio
from datetime import datetime
from typing import Optional
from uuid import uuid4


class MockKitService:
    """
    Mock Kit.com email service
    Simulates email sending without actually sending anything
    """
    
    def __init__(self):
        self.sent_emails = []  # Store for inspection
        self.send_count = 0
    
    async def send_email(
        self,
        to_email: str,
        to_name: str,
        subject: str,
        body: str,
        from_email: str = "partnerships@example.com",
        from_name: str = "Partnerships Team"
    ) -> dict:
        """
        Mock sending an email via Kit.com
        Returns success response with mock message ID
        """
        self.send_count += 1
        
        # Simulate API delay
        await asyncio.sleep(0.3)
        
        # Generate mock Kit.com message ID
        message_id = f"kit_msg_{uuid4().hex[:16]}"
        
        # Store email for inspection/debugging
        email_record = {
            "message_id": message_id,
            "to_email": to_email,
            "to_name": to_name,
            "subject": subject,
            "body": body,
            "from_email": from_email,
            "from_name": from_name,
            "sent_at": datetime.utcnow().isoformat(),
            "status": "sent"
        }
        self.sent_emails.append(email_record)
        
        # Return success response (mimics real Kit.com API)
        return {
            "success": True,
            "message_id": message_id,
            "status": "sent",
            "to": to_email,
            "sent_at": email_record["sent_at"]
        }
    
    # async def send_sequence(
    #     self,
    #     contacts: list[dict],
    #     campaign_id: str,
    #     templates: dict
    # ) -> dict:
    #     """
    #     Send initial email to multiple contacts
    #     Returns summary of sends
    #     """
    #     results = {
    #         "total_contacts": len(contacts),
    #         "sent": 0,
    #         "failed": 0,
    #         "message_ids": []
    #     }
        
    #     for contact in contacts:
    #         try:
    #             # Personalize template
    #             personalized_body = templates["initial"].replace(
    #                 "{{contact_first_name}}", contact.get("first_name", "there")
    #             ).replace(
    #                 "{{brand_name}}", contact.get("brand_name", "your brand")
    #             )
                
    #             personalized_subject = templates["subject"].replace(
    #                 "{{brand_name}}", contact.get("brand_name", "your brand")
    #             )
                
    #             # Send email
    #             result = await self.send_email(
    #                 to_email=contact["email"],
    #                 to_name=f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip(),
    #                 subject=personalized_subject,
    #                 body=personalized_body,
    #                 from_email=templates.get("from_email", "partnerships@example.com"),
    #                 from_name=templates.get("from_name", "Partnerships Team")
    #             )
                
    #             results["sent"] += 1
    #             results["message_ids"].append(result["message_id"])
                
    #         except Exception as e:
    #             results["failed"] += 1
    #             print(f"Failed to send to {contact['email']}: {e}")
        
    #     return results
    
    # async def get_email_status(self, message_id: str) -> dict:
    #     """
    #     Get status of a sent email (mock)
    #     """
    #     # Simulate API delay
    #     await asyncio.sleep(0.2)
        
    #     # Find email in our records
    #     email = next((e for e in self.sent_emails if e["message_id"] == message_id), None)
        
    #     if not email:
    #         return {
    #             "success": False,
    #             "error": "Message not found"
    #         }
        
    #     # Randomly simulate delivery and opens (for realism)
    #     import random
    #     delivered = random.random() > 0.05  # 95% delivery rate
    #     opened = delivered and random.random() > 0.70  # 30% open rate
        
    #     return {
    #         "success": True,
    #         "message_id": message_id,
    #         "status": "delivered" if delivered else "bounced",
    #         "delivered_at": email["sent_at"] if delivered else None,
    #         "opened_at": email["sent_at"] if opened else None,
    #         "opened": opened
    #     }
    
    def get_sent_emails(self, limit: int = 100) -> list[dict]:
        """
        Get list of sent emails (for debugging/testing)
        """
        return self.sent_emails[-limit:]
    
    def clear_history(self):
        """
        Clear sent email history (for testing)
        """
        self.sent_emails = []
        self.send_count = 0
    
    def get_stats(self) -> dict:
        """
        Get sending statistics
        """
        return {
            "total_sent": self.send_count,
            "emails_in_history": len(self.sent_emails)
        }


# Global mock instance
mock_kit_service = MockKitService()


# Webhook event simulator (for testing reply handling)
def simulate_reply_webhook(
    original_message_id: str,
    subscriber_email: str,
    reply_body: str,
    reply_subject: str = "Re: Partnership Opportunity"
) -> dict:
    """
    Simulate a Kit.com reply webhook
    Use this to test the reply classification endpoint
    """
    return {
        "event_type": "email.replied",
        "message_id": original_message_id,
        "subscriber_email": subscriber_email,
        "subject": reply_subject,
        "body": reply_body,
        "occurred_at": datetime.utcnow().isoformat(),
        "metadata": {
            "campaign_id": "test_campaign",
            "source": "mock"
        }
    }


# def simulate_open_webhook(message_id: str, subscriber_email: str) -> dict:
#     """Simulate an email open event"""
#     return {
#         "event_type": "email.opened",
#         "message_id": message_id,
#         "subscriber_email": subscriber_email,
#         "occurred_at": datetime.utcnow().isoformat()
#     }


# def simulate_bounce_webhook(message_id: str, subscriber_email: str, reason: str = "hard_bounce") -> dict:
#     """Simulate an email bounce event"""
#     return {
#         "event_type": "email.bounced",
#         "message_id": message_id,
#         "subscriber_email": subscriber_email,
#         "bounce_reason": reason,
#         "occurred_at": datetime.utcnow().isoformat()
#     }
