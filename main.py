from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.base import BaseHTTPMiddleware
from auth import verify_password, create_access_token, decode_access_token
import osint_logic

app = FastAPI()

# Mount static files (even if empty, good practice)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# Mock User DB
users_db = {
    "admin": "$2b$12$eNqMbhOMMNxLCEDDZgB3d.15CkIQgefhgKsD2jHQIpUaXZ6p5kwYy" # hash for "password"
}

# --- Middleware for Auth ---
# In FastAPI, we can use middleware to inject the user into the request state
# based on the cookie.
class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        token = request.cookies.get("access_token")
        request.state.user = None
        if token:
            if token.startswith("Bearer "):
                token = token.split(" ")[1]
            payload = decode_access_token(token)
            if payload:
                request.state.user = payload.get("sub")

        # Helper to access user in templates via request.user (needs a small trick or just pass request)
        # We'll patch the request object slightly or just rely on request.state in endpoints
        # But for Jinja, accessing `request.state.user` is verbose.
        # We will not patch request.user to avoid AttributeError on _CachedRequest.
        # Instead, we will access request.state.user in endpoints.

        response = await call_next(request)
        return response

app.add_middleware(AuthMiddleware)


# --- Dependencies ---
def login_required(request: Request):
    if not request.state.user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return request.state.user

# --- Routes ---

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login", response_class=HTMLResponse)
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    if username not in users_db or not verify_password(password, users_db[username]):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})

    access_token = create_access_token(data={"sub": username})
    response = RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return response

@app.get("/logout")
async def logout(request: Request):
    response = RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie("access_token")
    return response

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    if not getattr(request.state, "user", None):
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/lookup", response_class=HTMLResponse)
async def lookup_page(request: Request):
    if not getattr(request.state, "user", None):
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("lookup.html", {"request": request})

@app.post("/lookup", response_class=HTMLResponse)
async def lookup_do(request: Request, query: str = Form(...)):
    if not getattr(request.state, "user", None):
        return RedirectResponse(url="/login")

    results = {}
    is_email = "@" in query

    if is_email:
        results = osint_logic.check_email_info(query)
    else:
        results = osint_logic.check_username_availability(query)

    return templates.TemplateResponse("lookup.html", {
        "request": request,
        "query": query,
        "results": results,
        "is_email": is_email
    })

@app.get("/osint/{topic}", response_class=HTMLResponse)
async def osint_page(request: Request, topic: str):
    if not getattr(request.state, "user", None):
        return RedirectResponse(url="/login")

    # Sanitize topic for display
    # We can pass specific data based on topic if needed, but for now we use a generic template
    return templates.TemplateResponse("osint_generic.html", {"request": request, "topic_title": topic})
