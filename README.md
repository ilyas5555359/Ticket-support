# Ticket Support

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)

## Overview

**Ticket Support** is a modular backend application designed to centralize the management of users, products, shopping carts, and orders.

The project focuses on backend development, database integration, separation of responsibilities, and maintainable software architecture.

## Core Modules

| Module | Responsibility |
|---|---|
| Backend | Application configuration and initialization |
| Base | Shared application components |
| Users | User management |
| Products | Product management |
| Cart | Shopping cart management |
| Orders | Order management |
| Database | Persistent data storage |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web development framework |
| SQLite | Relational database |
| Git | Version control |
| GitHub | Source code management and collaboration |

## Project Structure

```text
Ticket-support/
├── backend/
├── base/
├── cart/
├── orders/
├── products/
├── users/
├── db.sqlite3
└── README.md
```

The application follows a modular structure, organizing different business responsibilities into dedicated components to improve readability, maintainability, and extensibility.

## Getting Started

### Prerequisites

Ensure the following tools are installed on your system:

- Python 3
- pip
- Git
- Python virtual environment support

### 1. Clone the repository

```bash
git clone https://github.com/ilyas5555359/Ticket-support.git
cd Ticket-support
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment.

**Linux / macOS:**

```bash
source venv/bin/activate
```

**Windows:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install django
```

Install any additional dependencies required by the project configuration.

### 4. Configure the database

From the directory containing `manage.py`, run:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create an administrator account

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

The application should be available at:

```text
http://127.0.0.1:8000/
```

## Development Objectives

- Apply backend development best practices.
- Implement a modular application architecture.
- Manage relational data efficiently.
- Improve code organization and maintainability.
- Strengthen collaborative software development skills.
- Apply version control throughout the development lifecycle.

## Future Improvements

- Enhanced authentication and authorization.
- Extended ticket management functionality.
- API documentation.
- Automated unit and integration testing.
- Docker containerization.
- Production-ready deployment.
- Improved security and performance.

## Project Repository

[github.com/ilyas5555359/Ticket-support](https://github.com/ilyas5555359/Ticket-support)

---

Developed collaboratively with a focus on software engineering, backend architecture, and continuous improvement.
