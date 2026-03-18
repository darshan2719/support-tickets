from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
from datetime import datetime

from ..database import get_db
from ..models.ticket import Ticket, TicketStatus, Priority, VALID_TRANSITIONS
from ..models.user import User, UserRole
from ..schemas.ticket import TicketCreate, TicketUpdate, TicketOut, TicketDetailOut, TicketStatusUpdate
from ..dependencies import get_current_user, require_role
from ..services.cache_service import CacheService

router = APIRouter(prefix="/tickets", tags=["tickets"])
cache = CacheService()
TICKETS_TTL = 120


# ── List tickets ──────────────────────────────────────────────────────────────

@router.get("/", response_model=dict)
async def list_tickets(
    status: Optional[TicketStatus] = None,
    priority: Optional[Priority] = None,
    assigned_to: Optional[UUID] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        cache_key = f"tickets:{status}:{priority}:{assigned_to}:{from_date}:{to_date}:{page}:{page_size}:{current_user.id}"
        cached = await cache.get(cache_key)
        if cached:
            return cached

        query = db.query(Ticket)

        if current_user.role == UserRole.support_agent:
            query = query.filter(Ticket.assigned_to == current_user.id)

        if status:
            query = query.filter(Ticket.status == status)
        if priority:
            query = query.filter(Ticket.priority == priority)
        if assigned_to:
            query = query.filter(Ticket.assigned_to == assigned_to)
        if from_date:
            query = query.filter(Ticket.created_at >= from_date)
        if to_date:
            query = query.filter(Ticket.created_at <= to_date)

        total = query.count()
        tickets = query.offset((page - 1) * page_size).limit(page_size).all()

        result = {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": [TicketOut.model_validate(t).model_dump(mode="json") for t in tickets],
        }
        await cache.set(cache_key, result, ttl=TICKETS_TTL)
        return result

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# ── Get single ticket ─────────────────────────────────────────────────────────

@router.get("/{ticket_id}", response_model=TicketDetailOut)
async def get_ticket(
    ticket_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        if (current_user.role == UserRole.support_agent and
                ticket.assigned_to != current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        return ticket

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# ── Create ticket ─────────────────────────────────────────────────────────────

@router.post("/", response_model=TicketOut, status_code=201)
async def create_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        # Validate assigned_to user exists if provided
        if payload.assigned_to:
            assigned_user = db.query(User).filter(
                User.id == payload.assigned_to
            ).first()
            if not assigned_user:
                raise HTTPException(
                    status_code=404,
                    detail="Assigned user not found"
                )

        ticket = Ticket(
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            status=TicketStatus.open,
            created_by=current_user.id,
            assigned_to=payload.assigned_to,
        )
        db.add(ticket)
        db.commit()
        db.refresh(ticket)

        await cache.delete_pattern("tickets:*")
        return ticket

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ── Update ticket ─────────────────────────────────────────────────────────────

@router.patch("/{ticket_id}", response_model=TicketOut)
async def update_ticket(
    ticket_id: UUID,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        if (current_user.role == UserRole.support_agent and
                ticket.assigned_to != current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        if payload.assigned_to:
            assigned_user = db.query(User).filter(
                User.id == payload.assigned_to
            ).first()
            if not assigned_user:
                raise HTTPException(
                    status_code=404,
                    detail="Assigned user not found"
                )

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(ticket, field, value)

        db.commit()
        db.refresh(ticket)

        await cache.delete_pattern("tickets:*")
        return ticket

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ── Update ticket status ──────────────────────────────────────────────────────

@router.patch("/{ticket_id}/status", response_model=TicketOut)
async def update_ticket_status(
    ticket_id: UUID,
    payload: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        if (current_user.role == UserRole.support_agent and
                ticket.assigned_to != current_user.id):
            raise HTTPException(status_code=403, detail="Access denied")

        if current_user.role == UserRole.viewer:
            raise HTTPException(
                status_code=403,
                detail="Viewers cannot update ticket status"
            )

        new_status = payload.status
        if new_status not in VALID_TRANSITIONS[ticket.status]:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot transition from '{ticket.status}' to '{new_status}'. "
                       f"Allowed: {[s.value for s in VALID_TRANSITIONS[ticket.status]]}"
            )

        ticket.status = new_status
        if new_status == TicketStatus.resolved:
            ticket.resolved_at = datetime.utcnow()

        db.commit()
        db.refresh(ticket)

        await cache.delete_pattern("tickets:*")
        return ticket

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ── Delete ticket (admin only) ────────────────────────────────────────────────

@router.delete("/{ticket_id}")
async def delete_ticket(
    ticket_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin)),
):
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        db.delete(ticket)
        db.commit()

        await cache.delete_pattern("tickets:*")
        return {"message": "Ticket deleted"}

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))