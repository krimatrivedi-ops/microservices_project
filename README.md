# Microservices Project

This project demonstrates a microservices architecture using FastAPI, Uvicorn, SQLAlchemy with SQLite, and JWT-based authentication. It comprises an API Gateway and three core services: an Authentication Service, a User Service, and a Task Service.

## 1. Architecture Decisions

*   **Microservices Pattern:** The application is broken down into small, independent services, each responsible for a specific domain (authentication, user management, task management).
*   **API Gateway:** A central entry point for all client requests, responsible for routing requests to the appropriate microservice, handling cross-cutting concerns like authentication, and providing a unified API.
*   **FastAPI & Uvicorn:** All services are built using the FastAPI web framework for building APIs and Uvicorn as the ASGI server for high performance.
*   **Individual Databases:** Each microservice maintains its own isolated SQLite database to ensure data independence and loose coupling.
*   **SQLAlchemy with Alembic:** SQLAlchemy is used as the ORM (Object-Relational Mapper) for database interactions, leveraging its asynchronous capabilities. Alembic is used for managing database migrations, allowing for schema evolution.
*   **JWT-based Authentication:** JSON Web Tokens (JWT) are used for secure authentication and authorization across services.

## 2. Service Communication Flow

The API Gateway acts as the orchestrator for all external requests.

1.  **Client Request:** A client (e.g., a web browser or mobile app) sends a request to the API Gateway.
2.  **API Gateway Routing:**
    *   The API Gateway (`api_gateway/app.py`) examines the request path.
    *   For paths like `/auth/*`, requests are directly forwarded to the Authentication Service.
    *   For paths like `/users/*` and `/tasks/*`, the API Gateway first performs authentication.
3.  **Authentication (for `/users` and `/tasks`):**
    *   The API Gateway's `get_current_user` dependency (defined in `api_gateway/dependencies/db.py`) intercepts requests.
    *   It extracts the JWT from the `Authorization: Bearer <token>` header.
    *   It decodes and validates the JWT using a shared `SECRET_KEY` and `ALGORITHM`.
    *   If the token is valid, the decoded payload (containing the `user_id`) is extracted.
    *   The `user_id` is then added as an `X-User-ID` header to the outgoing request to the downstream service, and the original `Authorization` header is removed to prevent token exposure.
4.  **Forwarding to Microservice:** The API Gateway uses `httpx` (an asynchronous HTTP client) to forward the request to the appropriate microservice (User Service or Task Service) based on environment variables (`USER_SERVICE_URL`, `TASK_SERVICE_URL`).
5.  **Microservice Processing:** The target microservice receives the request (potentially with the `X-User-ID` header for context) and processes it.
6.  **Response:** The microservice sends its response back to the API Gateway, which then relays it to the client.

Error handling is implemented to gracefully manage service unavailability or timeouts, returning appropriate HTTP status codes (e.g., 503, 504).

## 3. How Authentication Works

Authentication is primarily handled by the `auth_service` and enforced by the `api_gateway`.

*   **User Registration (`auth_service/routers/auth.py` -> `/auth/register`):**
    *   Clients send user credentials (e.g., email, password) to the `/auth/register` endpoint.
    *   The `AuthService` handles user creation and storage in the `auth_service.db` database.
*   **User Login (`auth_service/routers/auth.py` -> `/auth/login`):**
    *   Clients send user credentials to the `/auth/login` endpoint.
    *   The `AuthService` authenticates the user.
    *   Upon successful authentication, a JWT is generated. This token contains the user's ID (`sub` claim) and an expiration time.
    *   The JWT is signed using a secret key and algorithm configured in the `auth_service`.
    *   The generated JWT (access token) is returned to the client.
*   **API Gateway Token Validation (`api_gateway/dependencies/db.py`):**
    *   For protected routes (e.g., `/users/*`, `/tasks/*`), the API Gateway requires a valid JWT in the `Authorization` header.
    *   It decodes and verifies the token's signature and expiration using its configured `SECRET_KEY` and `ALGORITHM`.
    *   If valid, the user's ID from the token is extracted and passed to the downstream service via the `X-User-ID` header.
    *   If invalid or missing, a `401 Unauthorized` response is returned.
*   **Internal Token Validation (`auth_service/routers/auth.py` -> `/auth/validate-token`):**
    *   The `auth_service` provides an internal endpoint (`/auth/validate-token`) that can be used to explicitly validate a JWT and retrieve the associated user information. This can be used by other services for deeper validation if needed.

## 4. How to Run All Services

Follow these steps to set up and run all microservices locally.

### Prerequisites

*   Python 3.9+
*   `pip` (Python package installer)
*   `venv` (Python virtual environment module)

### Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd microservices_project
    ```

2.  **Set up Virtual Environments and Install Dependencies for Each Service:**

    Navigate into each service directory (`api_gateway`, `auth_service`, `user_service`, `task_service`), create a virtual environment, activate it, and install dependencies.

    ```bash
    # For api_gateway
    cd api_gateway
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    deactivate
    cd ..

    # For auth_service
    cd auth_service
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    deactivate
    cd ..

    # For user_service
    cd user_service
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    deactivate
    cd ..

    # For task_service
    cd task_service
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    deactivate
    cd ..
    ```

3.  **Create `.env` Files:**

    In each service directory, create a `.env` file and populate it with the necessary environment variables.

    *   **`api_gateway/.env`:**
        ```
        AUTH_SERVICE_URL=http://localhost:8001
        USER_SERVICE_URL=http://localhost:8002
        TASK_SERVICE_URL=http://localhost:8003
        SECRET_KEY=your_auth_secret_key   # same as auth service
        ALGORITHM=HS256
        ```

    *   **`auth_service/.env`:**
        ```
        SECRET_KEY=your_auth_secret_key
        ALGORITHM=HS256
        ACCESS_TOKEN_EXPIRE_MINUTES=60
        DATABASE_URL=sqlite+aiosqlite:///./auth_service.db
        ```

    *   **`user_service/.env`:**
        ```
        SECRET_KEY=your_user_secret_key
        ALGORITHM=HS256
        ACCESS_TOKEN_EXPIRE_MINUTES=60
        DATABASE_URL=sqlite+aiosqlite:///./user_service.db
        ```

    *   **`task_service/.env`:**
        ```
        SECRET_KEY=your_task_secret_key
        ALGORITHM=HS256
        ACCESS_TOKEN_EXPIRE_MINUTES=60
        DATABASE_URL=sqlite+aiosqlite:///./task_service.db
        ```
    **Note:** Ensure `SECRET_KEY` and `ALGORITHM` are consistent between `api_gateway` and `auth_service`. Replace `"YOUR_SUPER_SECRET_KEY"` with a truly strong, randomly generated key in a production environment.

4.  **Run Database Migrations for Each Service:**

    Activate the virtual environment in each service directory and run Alembic migrations.

    ```bash
    # For auth_service
    cd auth_service
    source venv/bin/activate
    alembic upgrade head
    deactivate
    cd ..

    # For user_service (if migrations exist, the initial folder structure suggests they might)
    cd user_service
    source venv/bin/activate
    alembic upgrade head
    deactivate
    cd ..

    # For task_service
    cd task_service
    source venv/bin/activate
    alembic upgrade head
    deactivate
    cd ..
    ```
    *(Note: `api_gateway` does not have a database, so no migrations are needed there.)*

### Running the Services

Open four separate terminal windows/tabs. In each window, navigate to the respective service directory, activate its virtual environment, and start the service.

1.  **Start Authentication Service (Port 8001):**
    ```bash
    cd auth_service
    source venv/bin/activate
    uvicorn main:app --reload --port 8001
    ```

2.  **Start User Service (Port 8002):**
    ```bash
    cd user_service
    source venv/bin/activate
    uvicorn main:app --reload --port 8002
    ```

3.  **Start Task Service (Port 8003):**
    ```bash
    cd task_service
    source venv/bin/activate
    uvicorn main:app --reload --port 8003
    ```

4.  **Start API Gateway (Port 8000):**
    ```bash
    cd api_gateway
    source venv/bin/activate
    uvicorn app:app --reload --port 8000
    ```

All services should now be running. You can access the API Gateway at `http://localhost:8000`.

## 1. Register a User

POST /auth/register
URL: http://localhost:8000/auth/register

Request Body:
```
{
    "email": "a49@example.com",
    "password": "123456"
}
```
## 2. Login

POST /auth/login
URL: http://localhost:8000/auth/login

Use the same email & password.

You will receive a JWT token:
```
{
    "access_token": "<TOKEN>",
    "token_type": "bearer"
}
```

Copy this token.
## 3. Get Current User Profile

GET /users/me
URL: http://localhost:8000/users/me

Add the JWT token in:

Authorization → Bearer Token

# 4. Create a Task

POST /tasks/
URL: http://localhost:8000/tasks/
Requires Authorization (Bearer token)

Request Body:
```
{
    "title": "12",
    "description": "00"
}
```
# 5. List All Tasks

GET /tasks
URL: http://localhost:8000/tasks

# 6. Get Task by ID

Example:

GET /tasks/3
GET /tasks/5

# 7. Update a Task

PUT /tasks/5

Request Body:
```
{
    "title": "1",
    "description": "00uiu"
}
```