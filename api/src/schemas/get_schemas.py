from pydantic import BaseModel

class TildaFormReceive(BaseModel):
    name: str
    phone: str
    email: str 
    city: str
    budget: str

class AmoCRMReceive(BaseModel):
    contact_id: int
    lead_id: int
    message_text: str