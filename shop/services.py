from decimal import Decimal
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Product, CampaignProduct, Order, OrderItem

@transaction.atomic
def create_order(user, items, coupon=None):
    products = {}
    quantities = {}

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
        print(quantity)
        if product.stock < quantity:
            raise ValidationError(f"Not enough stock for {product.name}")

        product.stock -= quantity
        product.save(update_fields=["stock"])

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
            "unit_price": unit_price
        })

    discount = Decimal("0.00")
    discount_description = ""

    final_amount = original_amount - discount

    order = Order.objects.create(
        user=user,
        status=Order.Status.PENDING,
        original_amount=original_amount,
        final_amount=final_amount,
        discount_description=discount_description,
        expires_at=now + timedelta(minutes=15),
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