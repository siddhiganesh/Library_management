# 📚 Library Management System

A simple web-based Library Management Application built using **Flask, Python, and Jinja2**.  
The system allows basic management of books, users, and borrowing transactions within a library.

---

## 🚀 Tech Stack

| Layer       | Technology        |
|------------|------------------|
| Backend    | Flask (Python)   |
| Templating | Jinja2           |
| Database   | SQLite / SQLAlchemy |
| Frontend   | HTML, CSS        |

---

## 🧠 Features

- Add, update, and delete books  
- Manage user/borrower records  
- Track book borrowing and returns  
- Basic CRUD operations for library management  
- Server-side rendering using Jinja templates  

---

## 🏗️ Project Structure
library-management/
│
├── app/
│ ├── init.py
│ ├── routes.py
│ ├── models.py
│ └── templates/
│ ├── base.html
│ ├── index.html
│ └── ...
│
├── static/
│ └── styles.css
│
├── requirements.txt
└── run.py


---

## ⚙️ Setup Guide

### 1. Clone the Repository

```bash
git clone https://github.com/siddhiganesh39/library-management.git
cd library-management
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
