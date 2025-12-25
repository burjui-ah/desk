from fastapi import APIRouter, Depends, HTTPException
from ..deps import get_current_user
from ..config import settings

import base64
from io import BytesIO

try:
    import qrcode
except Exception:  # pragma: no cover
    qrcode = None

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.get("/qr")
def get_feedback_qr(_=Depends(get_current_user)):
    """Возвращает ссылку на Google Forms и QR-код (base64 PNG)."""
    if not settings.google_form_url:
        raise HTTPException(status_code=400, detail="google_form_url is not configured")
    if qrcode is None:
        raise HTTPException(status_code=500, detail="qrcode library is not installed")

    img = qrcode.make(settings.google_form_url)
    bio = BytesIO()
    img.save(bio, format="PNG")
    png_b64 = base64.b64encode(bio.getvalue()).decode("utf-8")
    return {"form_url": settings.google_form_url, "png_base64": png_b64}
