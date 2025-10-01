from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from .. import models
from ..services.tasks import send_broadcast,get_db
from pydantic import BaseModel


router = APIRouter()
class MessageRequest(BaseModel):
    contact_id: int
    message: str

@router.post("/send-message")
async def send_message(request: MessageRequest, db: AsyncSession = Depends(get_db)):
    try:
        contact = await db.get(models.Contacts, request.contact_id)
        if not contact:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        generated_message = "Hello {name}, Diwali greetings! We wish you the best holiday. Namaste"
        
        send_broadcast.send(
            template_name="diwali_template",
            template_data={"body": request.message},
            recipients=[contact.phone],
            broadcastId="diwali_2025",
            API_url="https://graph.facebook.com/v20.0/{phone_id}/messages",
            headers={"Authorization": "Bearer TOKEN"},
            user_id=contact.user_id,
            image_id=None,
            body_parameters=None,
            Phone_id=None
        )

        return {"status": "Message queued", "contact_name": contact.name,"contact_phone":contact.phone,"message":generated_message}
    
    except Exception as e:
        print("Error in send_message:", e)
        raise HTTPException(status_code=500, detail=str(e))