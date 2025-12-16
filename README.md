# Little Lemon Eatery Booking System

A Django-based restaurant booking and food ordering system inspired by platforms like Glovo. This application allows users to browse restaurants, make reservations, order food, and manage their accounts with multi-language support.

## Overview

Little Lemon is a full-featured web application that replicates core functionality of food delivery and restaurant booking platforms. The system includes user authentication, product browsing, shopping cart, order management, and a multi-language interface.

## Technologies Used

* **Backend**: Python, Django 5.1.3
* **Database**: MySQL
* **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
* **Authentication**: Django Allauth (with Google & Facebook social login)
* **Internationalization**: Django i18n with 20+ language support
* **Email**: SMTP (Gmail)
* **Payment**: (In development)
* **API**: Django REST Framework

## Project Structure

The project follows a multi-app Django architecture:

* `restaurant/` - Core restaurant functionality and views
* `product/` - Product catalog and management  
* `cart/` - Shopping cart functionality
* `payment/` - Payment processing (in development)
* `templates/` - HTML templates with multi-language support
* `static/` - CSS, JavaScript, and image files

## Key Features

### User Management
* Registration with email validation
* Login with username/email
* Social login (Google & Facebook)
* Password reset via email
* Profile management (name, email, password)

### Restaurant & Ordering
* Browse restaurant listings
* View product catalogs with images and prices
* Shopping cart functionality
* Multi-language interface (20+ languages)
* Responsive design for mobile and desktop

### Account Features
* Dashboard with personalized greeting
* Order history tracking
* Language preference settings
* FAQ section
* Session-based navigation flow

## Multi-language Support

The application supports 20+ languages including:
* English, Spanish, French, Italian
* Russian, Ukrainian, Polish
* Armenian, Georgian, Kazakh
* And many more...

Users can switch languages from their account settings, with preferences saved via cookies.

## Installation & Setup

*Note: This project is currently in development and not ready for production deployment.*

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure MySQL database in `settings.py`
4. Set up environment variables for email and social auth
5. Run migrations: `python manage.py migrate`
6. Start development server: `python manage.py runserver`

## Current Status

This project is actively under development and collaboration. Several features are still being implemented:

* Payment processing integration
* Order completion flow
* Restaurant management backend
* Advanced search and filtering
* Mobile app development

## Security Features

* Password hashing and validation
* CSRF protection
* Session management with expiration
* Email verification for password reset
* Secure social authentication

## Contact & Collaboration

This project is open for collaboration. The system demonstrates a practical implementation of a food delivery platform using Django best practices.

---

*This project was inspired by Glovo's innovative approach to food delivery and restaurant services.*