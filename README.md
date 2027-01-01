# UrbanCart – E-Commerce Platform

## Assignment 9: E-Commerce Platform with Session Management, CRUD and RESTful API

UrbanCart is a Django e-commerce application offering a lifestyle product catalogue, customer accounts, session-based shopping bags, order management and REST APIs. Its responsive storefront uses a warm cream, charcoal and burnt-orange theme.

## Technology stack

- Python 3.14.6
- Django and Django REST Framework
- SQLite3
- HTML5, CSS3 and JavaScript
- Pillow and Django Session Framework

## Features

- Customer registration, login, logout and profile management.
- Product CRUD through Django Admin, image uploads and activation controls.
- Session-based shopping bag with quantity updates, removal and stock validation.
- Recently viewed products stored in the session.
- Checkout, order history, order details and pending order cancellation.
- Stock deduction on checkout and restoration on cancellation.
- Public product API reads, administrator-only product API writes and authenticated order reads.

## Project structure

assignment-9/
├── MiniEcom/          # Project configuration and URL routing
├── shop/              # Models, forms, views, serializers and API routes
├── templates/         # Storefront templates
├── static/            # CSS and JavaScript
├── media/             # Uploaded product images
├── manage.py
├── requirements.txt
└── README.md

## Database design

Customer profiles link to Django users. Each customer can have multiple orders. Each order contains order items referencing products, with quantity and purchase price. Cart quantities and recently viewed product IDs are stored in Django sessions.

## Installation

From the project directory on macOS:

```bash
python3 -m venv myenv
source myenv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 3002
```

## Application routes

| Route | Purpose |
|---|---|
| `/` | Product catalogue |
| `/register/` | Customer registration |
| `/login/` | Sign in |
| `/profile/` | Customer account |
| `/profile/edit/` | Edit profile |
| `/product/1/` | Product details |
| `/recently-viewed/` | Recently viewed products |
| `/cart/` | Shopping bag |
| `/checkout/` | Checkout (POST) |
| `/orders/` | Order history |
| `/admin/` | Administration |
| `/api/` | API root |

## REST API endpoints

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/products/` | Public |
| GET | `/api/products/1/` | Public for active products |
| POST | `/api/products/` | Administrator |
| PUT, PATCH | `/api/products/1/` | Administrator |
| DELETE | `/api/products/1/` | Administrator; referenced products protected |
| GET | `/api/orders/` | Authenticated; customer-owned orders or staff access |
| GET | `/api/orders/1/` | Authenticated; ownership enforced |

Example local API checks:

```bash
curl -i http://127.0.0.1:3002/api/products/
curl -i http://127.0.0.1:3002/api/products/1/
curl -i http://127.0.0.1:3002/api/orders/
curl -i -u YOUR_USERNAME http://127.0.0.1:3002/api/orders/
```

## Demonstration catalogue

| Product | Price (INR) | Stock |
|---|---:|---:|
| Travel Backpack | 1299 | 25 |
| Insulated Water Bottle | 699 | 40 |
| Classic Sneakers | 1899 | 30 |
| LED Desk Lamp | 999 | 20 |
| Premium Wallet | 599 | 35 |
| Ceramic Coffee Mug | 349 | 50 |
| Classic Wristwatch | 1499 | 15 |
| Canvas Tote Bag | 449 | 45 |

## Testing report

27 functional checks were reported as passed by the tester. Five API checks were verified from terminal responses on 14 December 2026.

| API test | Result |
|---|---|
| Product list | 200 OK |
| Product detail | 200 OK |
| Unauthenticated order access | 403 Forbidden |
| Authenticated order list | 200 OK |
| Unauthenticated product creation | 403 Forbidden |

The product list returned eight active products with image URLs. The authenticated order list returned a cancelled order. These are manual verification results, not an automated test-suite report.

## Security and limitations

Django authentication, password hashing, CSRF protection, POST-only sensitive operations, ownership checks and administrator permissions protect the application. Basic authentication is intended for local testing; production use requires HTTPS and hardened settings.

Order REST endpoints are read-only; order creation and cancellation use web views. Product and administrative order management use Django Admin. Direct administrative order changes do not automatically reconcile inventory. SQLite does not provide row-level locking through select_for_update; production concurrency requires further work. Profile deletion and authenticated administrator API writes have not been separately verified in the reported tests.

## Conclusion

UrbanCart demonstrates Django session management, CRUD operations, customer workflows and RESTful API integration in a responsive e-commerce application.

## Developed By

Yadu Krishna K P

Assignment 9 – Django E-Commerce Platform
