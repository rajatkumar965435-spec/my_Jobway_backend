# JobAway Backend

FastAPI backend for the JobAway application. It provides authentication, contact
form handling, email delivery, team management, and testimonial APIs.

## Technology Stack

- Python
- FastAPI
- MongoDB / PyMongo
- Pydantic
- JWT authentication
- Bcrypt password hashing
- Gmail SMTP or Resend for email delivery

## Project Structure

```text
backend/
├── app/
│   ├── auth.py
│   ├── main.py
│   ├── config/
│   │   └── database.py
│   └── models/
│       ├── contact.py
│       ├── email_model.py
│       ├── login.py
│       ├── ourteam.py
│       ├── register.py
│       ├── resetpassword.py
│       └── testimonials.py
├── .env
└── README.md
```

## Prerequisites

- Python 3.10 or newer
- MongoDB running locally or a MongoDB connection URI
- A Gmail account with an App Password, or a Resend API key

## Installation

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install the required packages:

```powershell
pip install fastapi uvicorn pymongo python-dotenv pydantic email-validator python-jose passlib bcrypt
```

## Environment Configuration

Create a `.env` file in the backend root:

```env
MONGO_URI=mongodb://localhost:27017/
JWT_SECRET=your_jwt_secret

MAIL=your-email@gmail.com
PASSCODE=your-gmail-app-password

FRONTEND_ORIGINS=http://localhost:3000,http://localhost:5173

# Optional: use Resend instead of Gmail SMTP
RESEND_API_KEY=
RESEND_FROM_EMAIL=onboarding@resend.dev
```

Do not commit the `.env` file or real credentials.

## Run the Server

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API will be available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

## API Routes

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health/welcome response |
| POST | `/contactform` | Save a contact enquiry and attempt email notification |
| POST | `/send-mail` | Send an email directly |
| POST | `/ourteam` | Add a team member |
| GET | `/ourteam` | Get all team members |
| POST | `/testimonials` | Add a testimonial |
| GET | `/testimonials` | Get all testimonials |
| POST | `/register` | Register a user |
| POST | `/login` | Authenticate a user and receive a JWT |

## Request Examples

### Register

```json
{
  "firstname": "Rajat",
  "email": "rajat@example.com",
  "password": "StrongPass1"
}
```

Passwords must contain at least eight characters, including a lowercase letter,
an uppercase letter, and a number.

### Login

```json
{
  "email": "rajat@example.com",
  "password": "StrongPass1"
}
```

### Contact Form

```json
{
  "name": "Rajat",
  "phone": "9876543210",
  "email": "rajat@example.com",
  "subject": "Job inquiry",
  "message": "I would like to know more."
}
```

### Team Member

```json
{
  "name": "Rajat",
  "designation": "Developer",
  "email": "rajat@example.com"
}
```

### Testimonial

```json
{
  "name": "Rajat",
  "designation": "Job Seeker",
  "description": "JobAway helped me find a great role.",
  "image": "https://example.com/profile.jpg"
}
```

## Email Configuration

If `RESEND_API_KEY` is set, the backend uses the Resend API. Otherwise, it uses
Gmail SMTP:

- Port 587 with STARTTLS
- SSL fallback on port 465

To test the configured Gmail account:

```powershell
.\venv\Scripts\python.exe app\models\test_mail.py
```

For Gmail, `PASSCODE` must be a Gmail App Password, not the normal account
password.

## Validation

Compile all Python files:

```powershell
.\venv\Scripts\python.exe -m compileall -q app
```
