from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.user import User
from app.models.user_subscription import UserSubscription

router = APIRouter(tags=["Users"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
def create_user(payload: dict, db: Session = Depends(get_db)):
    email = payload.get("email")
    phone = payload.get("phone_number")

    if not email and not phone:
        raise HTTPException(
            status_code=400,
            detail="Email or phone number is required",
        )

    user = User(
        email=email,
        phone_number=phone,
        country=payload.get("country"),
        region=payload.get("region"),
        city=payload.get("city"),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "user_id": user.id,
        "message": "User created successfully",
    }

@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(id=user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "user_id": user.id,
        "email": user.email,
        "phone_number": user.phone_number,
        "country": user.country,
        "region": user.region,
        "city": user.city,
        "created_at": user.created_at,
    }

@router.post("/{user_id}/subscribe")
def subscribe_user(
    user_id: int,
    payload: dict,
    db: Session = Depends(get_db),
):
    channel = payload.get("channel")
    frequency = payload.get("frequency", "daily")

    if channel not in ["email", "whatsapp"]:
        raise HTTPException(status_code=400, detail="Invalid channel")

    subscription = UserSubscription(
        user_id=user_id,
        channel=channel,
        category=payload.get("category"),
        frequency=frequency,
        emergency_enabled=payload.get("emergency_enabled", True),
        active=True,
    )

    db.add(subscription)
    db.commit()

    return {
        "message": "Subscription added",
        "channel": channel,
    }

@router.get("/{user_id}/subscriptions")
def list_subscriptions(user_id: int, db: Session = Depends(get_db)):
    subs = (
        db.query(UserSubscription)
        .filter_by(user_id=user_id, active=True)
        .all()
    )

    return [
        {
            "subscription_id": s.subscription_id,
            "channel": s.channel,
            "category": s.category,
            "frequency": s.frequency,
            "emergency_enabled": s.emergency_enabled,
        }
        for s in subs

    ]

@router.post("/unsubscribe/{subscription_id}")
def unsubscribe(
    subscription_id: int,
    db: Session = Depends(get_db),
):
    sub = (
        db.query(UserSubscription)
        .filter_by(subscription_id=subscription_id)
        .first()
    )

    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    sub.active = False
    db.commit()

    return {"message": "Unsubscribed successfully"}
