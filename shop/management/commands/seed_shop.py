from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from shop.models import (
    User,
    Category,
    Product,
    Campaign,
    CampaignProduct,
    Coupon,
    Order,
    OrderItem,
    Payment,
    Review,
)


class Command(BaseCommand):
    help = "Create or update demo data for the shop API."

    @transaction.atomic
    def handle(self, *args, **options):
        # WARNING: This removes ALL existing records from the shop
        # tables, including users, products, orders, payments and
        # reviews, before creating the demo dataset.
        #
        # Delete dependent records first to respect foreign keys.
        Review.objects.all().delete()
        Payment.objects.all().delete()
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Coupon.objects.all().delete()
        CampaignProduct.objects.all().delete()
        Product.objects.all().delete()
        Campaign.objects.all().delete()
        Category.objects.all().delete()
        User.objects.all().delete()

        now = timezone.now()

        # ---------------------------------------------------------
        # 1. Users
        # ---------------------------------------------------------
        users = {}
        user_data = [
            # username, email, password, role, is_staff, is_superuser
            ("demo_admin", "admin@example.com", "admin12345", User.Role.CUSTOMER, True, True),
            ("demo_admin2", "admin2@example.com", "admin12345", User.Role.CUSTOMER, True, True),
            ("seller_alex", "alex@example.com", "demo12345", User.Role.SELLER, False, False),
            ("seller_bella", "bella@example.com", "demo12345", User.Role.SELLER, False, False),
            ("seller_chris", "chris@example.com", "demo12345", User.Role.SELLER, False, False),
            ("alice", "alice@example.com", "demo12345", User.Role.CUSTOMER, False, False),
            ("bob", "bob@example.com", "demo12345", User.Role.CUSTOMER, False, False),
            ("charlie", "charlie@example.com", "demo12345", User.Role.CUSTOMER, False, False),
            ("david", "david@example.com", "demo12345", User.Role.CUSTOMER, False, False),
            ("emma", "emma@example.com", "demo12345", User.Role.CUSTOMER, False, False),
        ]

        for username, email, password, role, is_staff, is_superuser in user_data:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"email": email, "role": role},
            )
            user.email = email
            user.role = role
            user.is_staff = is_staff
            user.is_superuser = is_superuser
            user.set_password(password)
            user.save()
            users[username] = user

        sellers = [
            users["seller_alex"],
            users["seller_bella"],
            users["seller_chris"],
        ]

        # ---------------------------------------------------------
        # 2. Categories
        # ---------------------------------------------------------
        category_data = {
            "Electronics": "Electronic devices and computer accessories.",
            "Clothing": "Everyday clothing and footwear.",
            "Books": "Programming, technology and general books.",
            "Home & Living": "Useful products for home and office.",
        }

        categories = {}
        for name, description in category_data.items():
            category, _ = Category.objects.update_or_create(
                name=name,
                defaults={"description": description},
            )
            categories[name] = category

        # ---------------------------------------------------------
        # 3. Products
        # Prices are illustrative. Stock is the current available
        # stock; historical demo orders below do not deduct it again.
        # ---------------------------------------------------------
        product_data = [
            ("Laptop Pro", "High-performance laptop for work and study.", "Electronics", "24999.000", 25, 0),
            ("Wireless Mouse", "Ergonomic wireless mouse.", "Electronics", "499.000", 80, 0),
            ("Mechanical Keyboard", "Mechanical keyboard with tactile switches.", "Electronics", "1299.000", 45, 0),
            ("Gaming Monitor", "27-inch high-refresh-rate monitor.", "Electronics", "5999.000", 18, 1),
            ("USB-C Hub", "Multi-port USB-C adapter.", "Electronics", "799.000", 60, 1),
            ("Basic T-Shirt", "Comfortable cotton T-shirt.", "Clothing", "199.000", 100, 1),
            ("Hoodie", "Warm everyday hoodie.", "Clothing", "599.000", 55, 1),
            ("Jeans", "Classic straight-fit jeans.", "Clothing", "699.000", 40, 1),
            ("Sneakers", "Casual everyday sneakers.", "Clothing", "1199.000", 30, 1),
            ("Python Programming", "A practical introduction to Python.", "Books", "350.000", 70, 2),
            ("Algorithms Handbook", "An introduction to common algorithms.", "Books", "450.000", 50, 2),
            ("Database Design", "Relational database design fundamentals.", "Books", "399.000", 45, 2),
            ("Desk Lamp", "Adjustable LED desk lamp.", "Home & Living", "299.000", 65, 0),
            ("Office Chair", "Ergonomic chair for a home office.", "Home & Living", "2499.000", 20, 0),
            ("Water Bottle", "Reusable stainless-steel water bottle.", "Home & Living", "159.000", 90, 0),
        ]

        products = {}
        for name, description, category_name, price, stock, seller_index in product_data:
            product, _ = Product.objects.update_or_create(
                name=name,
                defaults={
                    "description": description,
                    "category": categories[category_name],
                    "price": Decimal(price),
                    "stock": stock,
                    "seller": sellers[seller_index],
                },
            )
            products[name] = product

        # ---------------------------------------------------------
        # 4. Campaigns
        # All three campaigns are active around the time the command
        # is run, making them convenient to test through the API.
        # ---------------------------------------------------------
        campaign_data = [
            ("Summer Sale", "Discounts on selected electronics and lifestyle products."),
            ("Winter Sale", "Seasonal discounts on selected products."),
            ("Diamond Exclusive", "An exclusive promotional campaign for testing."),
        ]

        campaigns = {}
        for name, description in campaign_data:
            campaign, _ = Campaign.objects.update_or_create(
                name=name,
                defaults={
                    "description": description,
                    "start_at": now - timedelta(days=7),
                    "end_at": now + timedelta(days=30),
                },
            )
            campaigns[name] = campaign

        campaign_product_data = [
            ("Summer Sale", "Laptop Pro", "22999.000", "2.00", "4.00", "6.00"),
            ("Summer Sale", "Wireless Mouse", "399.000", "1.00", "2.00", "3.00"),
            ("Summer Sale", "Mechanical Keyboard", "1099.000", "1.00", "3.00", "5.00"),
            ("Summer Sale", "Gaming Monitor", "5499.000", "2.00", "4.00", "6.00"),
            ("Summer Sale", "USB-C Hub", "699.000", "1.00", "2.00", "3.00"),
            ("Winter Sale", "Hoodie", "499.000", "1.00", "2.00", "3.00"),
            ("Winter Sale", "Jeans", "599.000", "1.00", "2.00", "3.00"),
            ("Winter Sale", "Sneakers", "999.000", "2.00", "3.00", "5.00"),
            ("Winter Sale", "Office Chair", "2199.000", "1.00", "2.00", "4.00"),
            ("Diamond Exclusive", "Python Programming", "299.000", "0.00", "0.00", "5.00"),
        ]

        for campaign_name, product_name, sale_price, silver, gold, diamond in campaign_product_data:
            CampaignProduct.objects.update_or_create(
                campaign=campaigns[campaign_name],
                product=products[product_name],
                defaults={
                    "sale_price": Decimal(sale_price),
                    "silver_bonus": Decimal(silver),
                    "gold_bonus": Decimal(gold),
                    "diamond_bonus": Decimal(diamond),
                },
            )

        # ---------------------------------------------------------
        # 5. Coupons
        # user=None means global. A category or campaign may be set
        # to restrict the coupon's scope.
        # ---------------------------------------------------------
        coupon_data = [
            ("GLOBAL10", None, None, None, "PERCENTAGE", "10.000", "500.000", 100),
            ("GLOBAL20", None, None, None, "PERCENTAGE", "20.000", "1000.000", 50),
            ("ELEC15", None, categories["Electronics"], None, "PERCENTAGE", "15.000", "1500.000", 40),
            ("BOOK5", None, categories["Books"], None, "FIXED", "50.000", "50.000", 100),
            ("WINTER50", None, None, campaigns["Winter Sale"], "FIXED", "50.000", "50.000", 60),
            ("SUMMER12", None, None, campaigns["Summer Sale"], "PERCENTAGE", "12.000", "800.000", 60),
            ("ALICE10", users["alice"], None, None, "PERCENTAGE", "10.000", "300.000", 5),
            ("BOB15", users["bob"], None, None, "PERCENTAGE", "15.000", "400.000", 5),
            ("CHARLIE20", users["charlie"], None, None, "PERCENTAGE", "20.000", "600.000", 5),
            ("DAVID25", users["david"], None, None, "PERCENTAGE", "25.000", "800.000", 5),
        ]

        for code, user, category, campaign, discount_type, value, cap, limit in coupon_data:
            Coupon.objects.update_or_create(
                user=user,
                code=code,
                defaults={
                    "category": category,
                    "campaign": campaign,
                    "discount_type": discount_type,
                    "discount_value": Decimal(value),
                    "max_discount": Decimal(cap),
                    "start_at": now - timedelta(days=1),
                    "end_at": now + timedelta(days=30),
                    "usage_limit": limit,
                    "used_count": 0,
                },
            )

        # ---------------------------------------------------------
        # 6. Orders and order items
        # Fixed marker strings make this command re-runnable.
        # These are sample historical records, so product stock
        # above is not changed a second time.
        # ---------------------------------------------------------
        order_specs = [
            {
                "key": "ALICE-1",
                "user": users["alice"],
                "status": Order.Status.CONFIRMED,
                "items": [("Laptop Pro", 1, "22999.000"), ("Wireless Mouse", 1, "399.000")],
                "original": "25498.000",
                "final": "23398.000",
                "description": "[DEMO:ALICE-1] Summer Sale sample purchase.",
            },
            {
                "key": "BOB-1",
                "user": users["bob"],
                "status": Order.Status.CONFIRMED,
                "items": [("Hoodie", 2, "499.000"), ("Jeans", 1, "599.000")],
                "original": "1897.000",
                "final": "1597.000",
                "description": "[DEMO:BOB-1] Winter Sale sample purchase.",
            },
            {
                "key": "CHARLIE-1",
                "user": users["charlie"],
                "status": Order.Status.CONFIRMED,
                "items": [("Python Programming", 1, "299.000"), ("Algorithms Handbook", 1, "450.000")],
                "original": "800.000",
                "final": "749.000",
                "description": "[DEMO:CHARLIE-1] Sample book purchase.",
            },
            {
                "key": "DAVID-1",
                "user": users["david"],
                "status": Order.Status.CANCELLED,
                "items": [("Gaming Monitor", 1, "5499.000")],
                "original": "5999.000",
                "final": "5499.000",
                "description": "[DEMO:DAVID-1] Cancelled order sample.",
            },
            {
                "key": "EMMA-1",
                "user": users["emma"],
                "status": Order.Status.EXPIRED,
                "items": [("Office Chair", 1, "2199.000")],
                "original": "2499.000",
                "final": "2199.000",
                "description": "[DEMO:EMMA-1] Expired order sample.",
            },
        ]

        orders = {}
        for spec in order_specs:
            expires_at = None
            if spec["status"] == Order.Status.EXPIRED:
                expires_at = now - timedelta(hours=1)

            order, _ = Order.objects.update_or_create(
                user=spec["user"],
                discount_description=spec["description"],
                defaults={
                    "status": spec["status"],
                    "original_amount": Decimal(spec["original"]),
                    "final_amount": Decimal(spec["final"]),
                    "expires_at": expires_at,
                },
            )
            orders[spec["key"]] = order

            for product_name, quantity, unit_price in spec["items"]:
                OrderItem.objects.update_or_create(
                    order=order,
                    product=products[product_name],
                    defaults={
                        "quantity": quantity,
                        "unit_price": Decimal(unit_price),
                    },
                )

        # ---------------------------------------------------------
        # 7. Payments
        # Confirmed orders have successful payments. The other two
        # examples have failed payments.
        # ---------------------------------------------------------
        payment_specs = [
            ("ALICE-1", "TXN-DEMO-ALICE-001", Payment.Status.SUCCEEDED),
            ("BOB-1", "TXN-DEMO-BOB-001", Payment.Status.SUCCEEDED),
            ("CHARLIE-1", "TXN-DEMO-CHARLIE-001", Payment.Status.SUCCEEDED),
            ("DAVID-1", "TXN-DEMO-DAVID-001", Payment.Status.FAILED),
            ("EMMA-1", "TXN-DEMO-EMMA-001", Payment.Status.FAILED),
        ]

        for order_key, transaction_id, payment_status in payment_specs:
            order = orders[order_key]
            Payment.objects.update_or_create(
                provider="DEMO",
                provider_transaction_id=transaction_id,
                defaults={
                    "order": order,
                    "amount": order.final_amount,
                    "status": payment_status,
                    "completed_at": now,
                },
            )

        # ---------------------------------------------------------
        # 8. Reviews
        # Reviews are attached to OrderItems, not directly to
        # Products. Only confirmed purchases receive reviews.
        # ---------------------------------------------------------
        review_specs = [
            ("ALICE-1", "Laptop Pro", "9.5", "Fast and reliable. Very happy with it."),
            ("ALICE-1", "Wireless Mouse", "8.5", "Comfortable and easy to use."),
            ("BOB-1", "Hoodie", "9.0", "Good material and comfortable fit."),
            ("CHARLIE-1", "Python Programming", "9.5", "Clear explanations and useful examples."),
        ]

        for order_key, product_name, rating, comment in review_specs:
            order = orders[order_key]
            order_item = OrderItem.objects.get(
                order=order,
                product=products[product_name],
            )
            Review.objects.update_or_create(
                order_item=order_item,
                defaults={
                    "user": order.user,
                    "rating": Decimal(rating),
                    "comment": comment,
                },
            )

        self.stdout.write(self.style.SUCCESS(
            "Demo shop data created/updated successfully.\n"
            "Admin: demo_admin / admin12345\n"
            "Second admin: demo_admin2 / admin12345\n"
            "Sellers: seller_alex, seller_bella, seller_chris / demo12345\n"
            "Customers: alice, bob, charlie, david, emma / demo12345"
        ))
