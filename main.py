from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database import SessionLocal, engine, Base
from models import User, Expense
from auth import hash_password, verify_password

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static",
)

templates = Jinja2Templates(directory="templates")


@app.get("/")
def home():
    return RedirectResponse("/login")


# REGISTER

@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"error": None},
    )


@app.post("/register")
def register(request: Request, username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()

    existing_user = db.query(User).filter(User.username == username).first()

    if existing_user:
        db.close()
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Username already exists."},
            status_code=400,
        )

    user = User(
        username=username,
        password=hash_password(password),
    )

    db.add(user)
    db.commit()
    db.close()

    return RedirectResponse(
        "/login",
        status_code=303,
    )


# LOGIN

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": None},
    )


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()

    user = db.query(User).filter(User.username == username).first()

    if user and verify_password(password, user.password):
        response = RedirectResponse(
            "/dashboard",
            status_code=303,
        )

        response.set_cookie(
            "user_id",
            str(user.id),
        )

        db.close()
        return response

    db.close()

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": "Invalid username or password."},
        status_code=400,
    )


# DASHBOARD

@app.get("/dashboard")
def dashboard(request: Request):
    user_id = request.cookies.get("user_id")

    if not user_id:
        return RedirectResponse(
            "/login",
            status_code=303,
        )

    db = SessionLocal()

    expenses = db.query(Expense).filter(Expense.user_id == int(user_id)).all()

    total = sum(expense.amount for expense in expenses)

    db.close()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "expenses": expenses,
            "total": total,
        },
    )


# ADD PAGE

@app.get("/add")
def add_page(request: Request):
    user_id = request.cookies.get("user_id")

    if not user_id:
        return RedirectResponse(
            "/login",
            status_code=303,
        )

    return templates.TemplateResponse(
        request=request,
        name="add_expense.html",
    )


# ADD EXPENSE

@app.post("/add")
def add_expense(
    request: Request,
    title: str = Form(...),
    category: str = Form(...),
    amount: float = Form(...),
):
    user_id = request.cookies.get("user_id")

    if not user_id:
        return RedirectResponse(
            "/login",
            status_code=303,
        )

    db = SessionLocal()

    expense = Expense(
        title=title,
        category=category,
        amount=amount,
        user_id=int(user_id),
    )

    db.add(expense)
    db.commit()

    db.close()

    return RedirectResponse(
        "/dashboard",
        status_code=303,
    )


# DELETE

@app.get("/delete/{expense_id}")
def delete_expense(expense_id: int):
    db = SessionLocal()

    expense = db.query(Expense).filter(Expense.id == expense_id).first()

    if expense:
        db.delete(expense)
        db.commit()

    db.close()

    return RedirectResponse(
        "/dashboard",
        status_code=303,
    )
