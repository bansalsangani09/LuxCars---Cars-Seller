# LuxCars | Premium Second Hand Cars Portal 🚗

A robust and user-friendly Django-based web application for listing, searching, and managing second-hand car advertisements.

## ✨ Features

- **User Authentication**: Secure Login and Registration system with custom password validation.
- **Car Listings**: Post ads for cars with details like brand, model, year, mileage, and photos.
- **Advanced Search**: Find the perfect car using keywords for brands, models, or locations.
- **Messaging System**: Direct communication between potential buyers and sellers.
- **Email Notifications**: Automated alerts for price drops and listing status (via Console/SMTP).
- **Responsive Design**: Built with Bootstrap 5 for a seamless experience on all devices.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Django 5.x
- Pillow (for image handling)

### 1. Setup Environment

# Create virtual environment
py -m venv venv

# Activate virtual environment
venv\Scripts\activate

### 2. Install Dependencies

py -m pip install django Pillow python-dotenv

### 3. Configure Environment Variables
Create a `.env` file in the root directory and add your credentials:
```env
DEBUG=True
SECRET_KEY=your-secret-key-here
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```
> [!IMPORTANT]
> To use Gmail, ensure you have an **App Password** generated from your Google Account settings.

### 4. Database Setup

py manage.py makemigrations
py manage.py migrate

### 5. Run the Project

py manage.py runserver

## 🛠️ Technology Stack
- **Backend**: Django 5.1
- **Database**: SQLite3
- **Frontend**: Bootstrap 5, FontAwesome 6
- **Config**: python-dotenv

## 📄 License
This project is open-source and available under the MIT License.
