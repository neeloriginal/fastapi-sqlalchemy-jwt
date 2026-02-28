# fastapi-sqlalchemy-jwt
Here is a clean and professional **README.md** content for your repository:

---

# 🚀 fastapi-sqlalchemy-jwt

A RESTful API built with FastAPI, SQLAlchemy, and JWT authentication featuring secure user registration, login, and protected CRUD operations.

---

## 📌 Features

* User Registration
* JWT Authentication (Login)
* Password Hashing with bcrypt
* Token Verification
* Protected Routes
* CRUD Operations for Users
* SQLite Database Integration

---

## 🛠 Tech Stack

* FastAPI
* SQLAlchemy
* SQLite
* PyJWT
* Passlib (bcrypt)
* Uvicorn

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/your-username/fastapi-sqlalchemy-jwt.git
cd fastapi-sqlalchemy-jwt
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv .env
```

Activate (Windows):

```bash
.env\Scripts\activate
```

---

### 3️⃣ Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy pyjwt
pip install python-multipart
pip install "passlib[bcrypt]==1.7.4" "bcrypt==3.2.2"
```

---

### 4️⃣ Run the Server

```bash
uvicorn main:app --reload
```

Server will start at:

```
http://127.0.0.1:8000
```

---

## 🔐 Authentication Flow

1. Register a new user → `/regiter`
2. Login → `/token`
3. Use returned Bearer Token in Authorization header
4. Access protected endpoints like:

   * `/profile`
   * `/users/`
   * `/verify-token`

---

## 📂 API Endpoints

| Method | Endpoint    | Description        |
| ------ | ----------- | ------------------ |
| POST   | /regiter    | Register new user  |
| POST   | /token      | Login & get JWT    |
| GET    | /profile    | Get logged-in user |
| GET    | /users/     | Get all users      |
| GET    | /users/{id} | Get user by ID     |
| POST   | /users/     | Create user        |
| PUT    | /users/{id} | Update user        |
| DELETE | /users/{id} | Delete user        |

---

## 📖 API Documentation

Interactive Swagger UI:

```
http://127.0.0.1:8000/docs
```

---

## 📌 Notes

* Uses bcrypt (72 byte password limit)
* JWT expiration time: 30 minutes
* SQLite database file: `users.db`

---

## 👨‍💻 Author

Sajal Das


