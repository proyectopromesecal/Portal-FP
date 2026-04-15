"""
API routes for pharmacy management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Farmacia
from schemas import FarmaciaCreate, FarmaciaUpdate, FarmaciaResponse
import subprocess
import platform
from datetime import datetime
import asyncio
from email_service import email_service

router = APIRouter(tags=["farmacias"])

@router.get("/farmacias", response_model=List[FarmaciaResponse])
def get_farmacias(db: Session = Depends(get_db)):
    """
    Get all pharmacies from the database
    """
    farmacias = db.query(Farmacia).all()
    return farmacias


@router.get("/farmacias/{farmacia_id}", response_model=FarmaciaResponse)
def get_farmacia(farmacia_id: int, db: Session = Depends(get_db)):
    """
    Get a specific pharmacy by ID
    """
    farmacia = db.query(Farmacia).filter(Farmacia.id == farmacia_id).first()
    if not farmacia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmacia with id {farmacia_id} not found"
        )
    return farmacia


@router.post("/farmacias", response_model=FarmaciaResponse, status_code=status.HTTP_201_CREATED)
def create_farmacia(farmacia: FarmaciaCreate, db: Session = Depends(get_db)):
    """
    Create a new pharmacy
    """
    db_farmacia = Farmacia(
        nombre=farmacia.nombre,
        direccion=farmacia.direccion,
        latitud=farmacia.latitud,
        longitud=farmacia.longitud,
        categoria=farmacia.categoria,
        region=farmacia.region,
        provincia=farmacia.provincia,
        contacto=farmacia.contacto,
        codigo=farmacia.codigo,
        ip=farmacia.ip,
        isp=farmacia.isp
    )
    db.add(db_farmacia)
    db.commit()
    db.refresh(db_farmacia)
    return db_farmacia


@router.put("/farmacias/{farmacia_id}", response_model=FarmaciaResponse)
def update_farmacia(
    farmacia_id: int,
    farmacia: FarmaciaUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing pharmacy
    """
    db_farmacia = db.query(Farmacia).filter(Farmacia.id == farmacia_id).first()
    if not db_farmacia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmacia with id {farmacia_id} not found"
        )
    
    # Update fields
    data = farmacia.dict(exclude_unset=True)
    print(f"DEBUG: Updating farmacia {farmacia_id} with data: {data}")
    
    for key, value in data.items():
        has_field = hasattr(db_farmacia, key)
        print(f"DEBUG: Setting {key} to {value} (exists: {has_field})")
        if has_field:
            setattr(db_farmacia, key, value)
    
    try:
        db.commit()
        db.refresh(db_farmacia)
        print(f"DEBUG: Update successful for id {farmacia_id}")
    except Exception as e:
        db.rollback()
        print(f"DEBUG: Update failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
        
    return db_farmacia


@router.delete("/farmacias/{farmacia_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_farmacia(farmacia_id: int, db: Session = Depends(get_db)):
    """
    Delete a pharmacy
    """
    db_farmacia = db.query(Farmacia).filter(Farmacia.id == farmacia_id).first()
    if not db_farmacia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmacia with id {farmacia_id} not found"
        )
    
    db.delete(db_farmacia)
    db.commit()
    return None


@router.post("/farmacias/{farmacia_id}/check")
async def check_farmacia_status(farmacia_id: int, db: Session = Depends(get_db)):
    """
    Check if a pharmacy's IP is reachable (Ping)
    """
    farmacia = db.query(Farmacia).filter(Farmacia.id == farmacia_id).first()
    if not farmacia:
        raise HTTPException(status_code=404, detail="Farmacia not found")
    
    if not farmacia.ip:
        raise HTTPException(status_code=400, detail="Farmacia has no IP configured")
    
    # Ping logic
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    command = ['ping', param, '1', farmacia.ip]
    
    try:
        # Run ping command
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        is_online = process.returncode == 0
        
        # Update database
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        farmacia.estado_conexion = 1 if is_online else 0
        farmacia.fecha_ultimo_chequeo = now
        
        db.commit()
        db.refresh(farmacia)
        
        return {
            "id": farmacia.id,
            "nombre": farmacia.nombre,
            "ip": farmacia.ip,
            "online": is_online,
            "ultimo_chequeo": now
        }
    except Exception as e:
        print(f"Error pinging {farmacia.ip}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error checking connectivity: {str(e)}")


@router.get("/debug")
def debug_endpoint():
    return {"message": "Router is working", "path": "/api/debug"}

@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """
    Get dashboard statistics
    """
    total = db.query(Farmacia).count()
    online = db.query(Farmacia).filter(Farmacia.estado_conexion == 1).count()
    offline = total - online
    
    return {
        "total_farmacias": total,
        "online": online,
        "offline": offline,
        "claro": db.query(Farmacia).filter(Farmacia.isp.ilike('%claro%')).count(),
        "altice": db.query(Farmacia).filter(Farmacia.isp.ilike('%altice%')).count()
    }


from fastapi import File, UploadFile, Form, BackgroundTasks
import msal
import httpx
import base64
from typing import List
import os

# Azure OAuth2 / Microsoft Graph Configuration
CLIENT_ID = os.getenv("AZURE_CLIENT_ID")
TENANT_ID = os.getenv("AZURE_TENANT_ID")
CLIENT_SECRET = os.getenv("AZURE_CLIENT_SECRET")
SENDER_EMAIL = os.getenv("MAIL_SENDER_ADDRESS", "mesa.hector@promesecal.gob.do")
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES = ["https://graph.microsoft.com/.default"]

async def send_graph_email(subject: str, html_body: str, recipient: str, attachments: List[UploadFile] = []):
    """
    Sends an email using Microsoft Graph API with Client Credentials flow.
    """
    # 1. Get Access Token
    app = msal.ConfidentialClientApplication(CLIENT_ID, authority=AUTHORITY, client_credential=CLIENT_SECRET)
    result = app.acquire_token_silent(SCOPES, account=None)
    if not result:
        result = app.acquire_token_for_client(scopes=SCOPES)
    
    if "access_token" not in result:
        print(f"❌ Failed to acquire token: {result.get('error_description')}")
        return

    access_token = result["access_token"]
    
    # 2. Prepare Email Payload
    email_data = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": html_body
            },
            "toRecipients": [{"emailAddress": {"address": recipient}}],
            "attachments": []
        }
    }

    # 3. Add Attachments
    for file in attachments:
        content = await file.read()
        encoded_content = base64.b64encode(content).decode("utf-8")
        email_data["message"]["attachments"].append({
            "@odata.type": "#microsoft.graph.fileAttachment",
            "name": file.filename,
            "contentType": file.content_type,
            "contentBytes": encoded_content
        })
        await file.seek(0) # Reset file pointer for next use if needed

    # 4. Send via Graph API
    url = f"https://graph.microsoft.com/v1.0/users/{SENDER_EMAIL}/sendMail"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=email_data)
        if response.status_code == 202:
            print(f"✅ Email sent successfully to {recipient}")
        else:
            print(f"❌ Failed to send email: {response.status_code} - {response.text}")

@router.post("/support/case", status_code=status.HTTP_201_CREATED)
async def create_support_ticket(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    description: str = Form(...),
    error_type: str = Form(...),
    farmacia_id: int = Form(...),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db)
):
    """
    Create a new support ticket and send email using Microsoft Graph
    """
    print(f"DEBUG: Endpoint /support/case hit. ID received: {farmacia_id}")
    try:
        farmacia = db.query(Farmacia).filter(Farmacia.id == farmacia_id).first()
        if not farmacia:
            raise HTTPException(status_code=404, detail=f"Farmacia with id {farmacia_id} not found")
        
        # Prepare Email Content
        html_content = f"""
        <div style="font-family: Arial, sans-serif; padding: 20px;">
            <h2 style="color: #137286;">Nuevo Caso de Soporte: {title}</h2>
            <p><strong>Tipo de Error:</strong> <span style="color: #e11d48;">{error_type}</span></p>
            <p><strong>Descripción:</strong><br>{description}</p>
            <hr>
            <h3>Datos Técnicos de la Farmacia</h3>
            <table style="width: 100%; border-collapse: collapse;">
                <tr><td style="padding: 5px; border-bottom: 1px solid #eee;"><strong>Nombre:</strong></td><td style="padding: 5px; border-bottom: 1px solid #eee;">{farmacia.nombre}</td></tr>
                <tr><td style="padding: 5px; border-bottom: 1px solid #eee;"><strong>Código:</strong></td><td style="padding: 5px; border-bottom: 1px solid #eee;">{farmacia.codigo}</td></tr>
                <tr><td style="padding: 5px; border-bottom: 1px solid #eee;"><strong>IP:</strong></td><td style="padding: 5px; border-bottom: 1px solid #eee;">{farmacia.ip}</td></tr>
                <tr><td style="padding: 5px; border-bottom: 1px solid #eee;"><strong>Contacto:</strong></td><td style="padding: 5px; border-bottom: 1px solid #eee;">{farmacia.contacto}</td></tr>
                <tr><td style="padding: 5px; border-bottom: 1px solid #eee;"><strong>Ubicación:</strong></td><td style="padding: 5px; border-bottom: 1px solid #eee;">{farmacia.provincia}, {farmacia.region}</td></tr>
            </table>
        </div>
        """

        recipient = "mesadeayuda@promesecal.gob.do"
        subject = f"[Ticket Soporte] {title} - {farmacia.nombre}"
        
        # Add to background tasks
        background_tasks.add_task(email_service.send_email, [recipient], subject, html_content)
        
        return {"status": "success", "message": "Email queued via SMTP", "ticket_id": farmacia_id}

    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
