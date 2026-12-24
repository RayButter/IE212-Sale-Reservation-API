from decimal import Decimal
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from django.db.models import F

from rest_framework.exceptions import ValidationError

from .models import Product, CampaignProduct, Order, OrderItem, Coupon, Payment
from uuid import uuid4

@transaction.atomic
def return_stock(order):
    for item in order.items.all():
        product = Product.objects.select_for_update().get(pk=item.product_id)
        product.stock += item.quantity
        product.save(update_fields=["stock"])

@transaction.atomic
def expire_orders(user=None):
    orders = Order.objects.filter(
        status=Order.Status.PENDING,
        expires_at__lte=timezone.now(),
    )

    if user is not None:
        orders = orders.filter(user=user)

    for order in orders:
        return_stock(order)
        order.status = Order.Status.EXPIRED
        order.save(update_fields=["status"])

@transaction.atomic
def create_order(user, items, coupon=None):
    products = {}
    quantities = {}
    campaigns = {}
    prices = {}

    for item in items:
        product = item["product"]
        quantity = item["quantity"]

        products[product.id] = product
        quantities[product.id] = quantities.get(product.id, 0) + quantity

    original_amount = Decimal("0.000")
    now = timezone.now()

    orders = []
    for product_id, quantity in quantities.items():
        product = products[product_id]
        updated = Product.objects.filter(pk=product_id, stock__gte=quantity).update(stock=F("stock") - quantity)

        if updated == 0:
            raise ValidationError(f"Not enough stock for {product.name}")
        
        campaign_product = (
            CampaignProduct.objects
            .filter(
                product=product,
                campaign__start_at__lte=now,
                campaign__end_at__gt=now,
            )
            .select_related("campaign")
            .first()
        )

        unit_price = product.price
        if campaign_product:
            unit_price = campaign_product.sale_price

        original_amount += unit_price * quantity
        orders.append({
            "product": product,
            "quantity": quantity,
            "unit_price": unit_price,
        })

        campaigns[product.id] = campaign_product.campaign if campaign_product else None
        prices[product.id] = unit_price * quantity

    discount = Decimal("0.000")
    discount_description = ""

    if coupon != None:
        coupon_obj = Coupon.objects.filter(code=coupon, user=user).first()
        if coupon_obj == None:
            coupon_obj = Coupon.objects.filter(code=coupon, user__isnull=True).first()
            if coupon_obj == None:
                raise ValidationError(f"Coupon {coupon} doesn't exist")

        if now < coupon_obj.start_at or now >= coupon_obj.end_at:
            raise ValidationError(f"Coupon {coupon} expired")

        if coupon_obj.usage_limit == coupon_obj.used_count:
            raise ValidationError(f"Coupon {coupon} has no more usage left")

        total_applied = 0
        for product_id, quantity in quantities.items():
            product = products[product_id]
            apply = True

            if coupon_obj.campaign != None:
                if campaigns[product.id] == None or campaigns[product.id].id != coupon_obj.campaign_id:
                    apply = False

            if coupon_obj.category != None:
                if product.category == None or product.category_id != coupon_obj.category_id:
                    apply = False   

            if apply:
                discount_description += f"- Applied coupon on {product.name}\n"
                total_applied += prices[product.id]

        if coupon_obj.discount_type == Coupon.DiscountType.FIXED:
            discount = min(coupon_obj.discount_value, total_applied)
        else:
            discount = total_applied * coupon_obj.discount_value / 100

        discount = min(discount, coupon_obj.max_discount)
        discount_description += f"- Discount: {discount}"

    final_amount = original_amount - discount
    order = Order.objects.create(
        user=user,
        status=Order.Status.PENDING,
        original_amount=original_amount,
        final_amount=final_amount,
        discount_description=discount_description,
        expires_at=now + timedelta(minutes=15),
        coupon=coupon_obj
    )

    OrderItem.objects.bulk_create([
        OrderItem(
            order=order,
            product=item["product"],
            quantity=item["quantity"],
            unit_price=item["unit_price"],
        )
        for item in orders
    ])

    return order

@transaction.atomic
def process_payment(order, result):
    expire_orders(order.user)
    order.refresh_from_db()

    if order.status != Order.Status.PENDING:
        raise ValueError(f"This cannot be completed (Reason: Order is {order.status})")

    payment = Payment.objects.create(
        order=order,
        provider="MOCK",
        amount=order.final_amount,
        status=(Payment.Status.SUCCEEDED if result == "SUCCESS" else Payment.Status.FAILED),
        provider_transaction_id=str(uuid4()),
        completed_at=timezone.now(),
    )

    if result == "SUCCESS":
        order.coupon.used_count += 1
        order.status = Order.Status.CONFIRMED
        order.save(update_fields=["status"])
        order.coupon.save(update_fields=["used_count"])

    return payment

@transaction.atomic
def cancel_order(order):
    order = Order.objects.select_for_update().get(pk=order.pk)
    expire_orders(order.user)
    order.refresh_from_db()

    if order.status != Order.Status.PENDING:
        raise ValueError("Only pending orders can be cancelled.")

    return_stock(order)
    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status"])

    return order
