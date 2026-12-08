import json
import uuid
from datetime import datetime, timedelta, timezone
import razorpay
from flask import Blueprint, request, jsonify, current_app
from app.extensions import db, csrf
from app.models import PaymentOrder, PaymentEvent, Membership
from app.security import login_required

payments_bp = Blueprint("payments", __name__, url_prefix="/api/payments")


def _get_razorpay_client():
    key_id = current_app.config["RAZORPAY_KEY_ID"]
    key_secret = current_app.config["RAZORPAY_KEY_SECRET"]
    if not key_id or not key_secret:
        raise RuntimeError("Razorpay credentials are not configured on the server.")
    return razorpay.Client(auth=(key_id, key_secret))


def _activate_membership_idempotent(order: PaymentOrder, payment_id: str, signature: str = None):
    if order.status == "paid":
        return Membership.query.filter_by(payment_order_id=order.id).first()

    plan = current_app.config["PLANS"].get(order.plan_code)
    if not plan:
        raise ValueError("Invalid plan in order.")

    now = datetime.now(timezone.utc)
    latest_active = (
        Membership.query.filter(
            Membership.user_id == order.user_id,
            Membership.status == "active",
            Membership.expires_at > now,
        )
        .order_by(Membership.expires_at.desc())
        .first()
    )
    starts_at = latest_active.expires_at if latest_active else now
    if starts_at.tzinfo is None:
        starts_at = starts_at.replace(tzinfo=timezone.utc)
    expires_at = starts_at + timedelta(days=plan["days"])

    order.status = "paid"
    order.razorpay_payment_id = payment_id
    if signature:
        order.razorpay_signature = signature
    order.paid_at = now

    membership = Membership(
        user_id=order.user_id,
        plan_code=order.plan_code,
        status="active",
        starts_at=starts_at,
        expires_at=expires_at,
        payment_order_id=order.id,
    )
    db.session.add(membership)
    db.session.commit()
    return membership


@payments_bp.get("/plans")
def list_plans():
    return jsonify({"plans": [{"code": k, **v} for k, v in current_app.config["PLANS"].items()]})


@payments_bp.post("/create-order")
@login_required
def create_order(user):
    data = request.get_json(silent=True) or {}
    plan_code = data.get("plan_code")
    plan = current_app.config["PLANS"].get(plan_code)
    if not plan:
        return jsonify({"error": "Invalid membership plan selected."}), 400

    try:
        client = _get_razorpay_client()
        receipt = f"ss2_{user.id}_{uuid.uuid4().hex[:10]}"
        rzp_order = client.order.create({
            "amount": plan["amount_paise"],
            "currency": "INR",
            "receipt": receipt,
            "notes": {"user_id": str(user.id), "plan_code": plan_code},
        })
    except Exception as exc:
        return jsonify({"error": f"Failed to create Razorpay order: {str(exc)}"}), 502

    order = PaymentOrder(
        user_id=user.id,
        plan_code=plan_code,
        amount_paise=plan["amount_paise"],
        currency="INR",
        razorpay_order_id=rzp_order["id"],
        status="created",
        receipt=receipt,
    )
    db.session.add(order)
    db.session.commit()

    return jsonify({
        "order_id": rzp_order["id"],
        "amount": plan["amount_paise"],
        "currency": "INR",
        "key_id": current_app.config["RAZORPAY_KEY_ID"],
        "plan": {"code": plan_code, **plan},
        "prefill": {"name": user.name, "email": user.email, "contact": user.mobile},
    }), 201


@payments_bp.post("/verify")
@login_required
def verify_payment(user):
    data = request.get_json(silent=True) or {}
    rzp_order_id = data.get("razorpay_order_id")
    rzp_payment_id = data.get("razorpay_payment_id")
    rzp_signature = data.get("razorpay_signature")

    if not all([rzp_order_id, rzp_payment_id, rzp_signature]):
        return jsonify({"error": "Missing payment verification fields."}), 400

    order = PaymentOrder.query.filter_by(razorpay_order_id=rzp_order_id, user_id=user.id).first()
    if not order:
        return jsonify({"error": "Payment order not found."}), 404

    if order.status == "paid":
        return jsonify({"message": "Payment already verified and membership active."})

    try:
        client = _get_razorpay_client()
        client.utility.verify_payment_signature({
            "razorpay_order_id": rzp_order_id,
            "razorpay_payment_id": rzp_payment_id,
            "razorpay_signature": rzp_signature,
        })
    except Exception:
        order.status = "failed"
        db.session.commit()
        return jsonify({"error": "Invalid payment signature. Membership not activated."}), 400

    membership = _activate_membership_idempotent(order, rzp_payment_id, rzp_signature)
    return jsonify({
        "message": "Payment verified successfully! Membership is now active.",
        "membership": {
            "plan_code": membership.plan_code,
            "status": membership.status,
            "starts_at": membership.starts_at.isoformat(),
            "expires_at": membership.expires_at.isoformat(),
        },
    })


@payments_bp.post("/webhook")
@csrf.exempt
def razorpay_webhook():
    payload_bytes = request.get_data()
    signature = request.headers.get("X-Razorpay-Signature", "")
    webhook_secret = current_app.config["RAZORPAY_WEBHOOK_SECRET"]

    if not webhook_secret:
        return jsonify({"error": "Webhook secret not configured"}), 500

    try:
        client = _get_razorpay_client()
        client.utility.verify_webhook_signature(
            payload_bytes.decode("utf-8"), signature, webhook_secret
        )
    except Exception:
        return jsonify({"error": "Invalid webhook signature"}), 400

    payload = json.loads(payload_bytes.decode("utf-8"))
    event_type = payload.get("event", "")
    payment_entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
    rzp_order_id = payment_entity.get("order_id")
    rzp_payment_id = payment_entity.get("id")
    event_id = request.headers.get("X-Razorpay-Event-Id") or f"{event_type}:{rzp_payment_id}"

    existing_event = PaymentEvent.query.filter_by(event_id=event_id).first()
    if existing_event and existing_event.processed:
        return jsonify({"status": "already_processed"}), 200

    if not existing_event:
        existing_event = PaymentEvent(
            event_id=event_id,
            event_type=event_type,
            razorpay_order_id=rzp_order_id,
            razorpay_payment_id=rzp_payment_id,
            payload_json=payload_bytes.decode("utf-8"),
            processed=False,
        )
        db.session.add(existing_event)
        db.session.flush()

    if event_type in ("payment.captured", "order.paid") and rzp_order_id and rzp_payment_id:
        order = PaymentOrder.query.filter_by(razorpay_order_id=rzp_order_id).first()
        if order:
            _activate_membership_idempotent(order, rzp_payment_id)
    elif event_type == "payment.failed" and rzp_order_id:
        order = PaymentOrder.query.filter_by(razorpay_order_id=rzp_order_id).first()
        if order and order.status == "created":
            order.status = "failed"

    existing_event.processed = True
    db.session.commit()
    return jsonify({"status": "ok"}), 200


@payments_bp.get("/history")
@login_required
def payment_history(user):
    orders = PaymentOrder.query.filter_by(user_id=user.id).order_by(PaymentOrder.created_at.desc()).all()
    memberships = Membership.query.filter_by(user_id=user.id).order_by(Membership.created_at.desc()).all()
    return jsonify({
        "orders": [
            {
                "id": o.id,
                "plan_code": o.plan_code,
                "amount_inr": o.amount_paise // 100,
                "razorpay_order_id": o.razorpay_order_id,
                "razorpay_payment_id": o.razorpay_payment_id,
                "status": o.status,
                "created_at": o.created_at.isoformat(),
                "paid_at": o.paid_at.isoformat() if o.paid_at else None,
            }
            for o in orders
        ],
        "memberships": [
            {
                "id": m.id,
                "plan_code": m.plan_code,
                "status": m.status,
                "starts_at": m.starts_at.isoformat(),
                "expires_at": m.expires_at.isoformat(),
            }
            for m in memberships
        ],
    })
