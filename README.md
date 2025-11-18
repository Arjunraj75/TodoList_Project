## 1. Setup and Installation

### Prerequisites
*   Python 3.10+
*   Django==5.2.8

### Enviroments 
* **EMAIL_USER_ADDRESS**=""   # Sender email address
* **EMAIL_PASSWORD**=""        # Email password / App-specific password
* **RECIPIENT_EMAIL**=""       # Email where notifications should be sent


### Steps
1.  **Clone the repository:**
    In a real-world scenario, you would clone the repository. For this submission, assume the contents of the ZIP file are extracted.

2.  **Install Dependencies:**
    Navigate to the project root directory and install the required packages:
    \`\`\`bash command 
    pip install -r requirements.txt
    \`\`\`

3.  **Run the Application:**
    Since we are using raw SQLite and not Django ORM, there is no need to run `makemigrations` or `migrate`. The database table is created automatically when the application starts and the `task_crud/db.py` module is imported.

    Start the Django development server:
    \`\`\`bash command 
    python manage.py runserver
    \`\`\`

    The application will be available at [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

## 2. Web Interface Usages

The web interface provides a clean, intuitive way to manage tasks:

*   **View Tasks:** Access the home page at `/` to see the list of all tasks.
*   **Add Task:** Click the "Add New Task" button or navigate to `/add/`.
*   **Edit Task:** Click the "Edit" button next to any task or navigate to `/edit/<task_id>/`.
*   **Delete Task:** Click the "Delete" button next to any task.

## 3. Task API Documentation

The API is designed to be RESTful, accepting and returning JSON data. The base URL for all API endpoints is `/api/tasks/`.

### Task Data Structure

| Field | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `id` | Integer | Unique identifier for the task (read-only) | `1` |
| `title` | String | The title of the task (Required) | `"Review Project Code"` |
| `description` | String | Detailed description of the task | `"Check for best practices and security issues."` |
| `due_date` | String | Due date in YYYY-MM-DD format (Optional) | `"2025-12-31"` |
| `status` | String | Current status of the task | `"In Progress"` |

**Valid Status Values:** \`To Do\`, \`In Progress\`, \`Done\`

### Endpoints

#### 1. List Tasks & Create Task

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| **GET** | `/api/tasks/` | Retrieves a list of all tasks. |
| **POST** | `/api/tasks/` | Creates a new task. |

**GET /api/tasks/**

*   **Response (200 OK):**
    \`\`\`json
    [
      {
        "id": 1,
        "title": "Taking Python assignment",
        "description": "Taking interview",
        "due_date": "2025-11-18",
        "status": "To Do"
      }
    ]
    \`\`\`

**POST /api/tasks/**

*   **Request Body:**
    \`\`\`json
    {
      "title": "Python Interview",
      "description": "Taking the interview of 3 years of exeperience Person",
      "due_date": "2025-11-18",
      "status": "In Progress"
    }
    \`\`\`
*   **Response (201 Created):** Returns the newly created task object, including its `id`.

#### 2. Retrieve, Update, & Delete Task

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| **GET** | `/api/tasks/<int:task_id>/` | Retrieves a single task by ID. |
| **PUT** | `/api/tasks/<int:task_id>/` | Updates an existing task by ID. |
| **DELETE** | `/api/tasks/<int:task_id>/` | Deletes a task by ID. |

**PUT /api/tasks/<int:task_id>/**

*   **Request Body:** Same structure as POST, but only fields to be updated are required. All fields are validated.
*   **Response (200 OK):** Returns the updated task object.

**DELETE /api/tasks/<int:task_id>/**

*   **Response (204 No Content):** Successful deletion.

## 4. Testing

The project includes comprehensive unit tests for both the API and the web views.

### Running Tests
1.  Ensure you have all dependencies installed (`pip install -r requirements.txt`)

## 5. Additional Notes

### Database
The application uses a raw SQLite implementation in `task_crud/db.py`. This file handles the connection, table creation, and all CRUD logic, fulfilling the requirement to avoid the Django ORM. The database file is `db.sqlite3` in the project root.

### Logging
Logging is configured in `task_manager_project/settings.py`. All API and web view operations are logged to the console and to a file named `task_manager.log` in the project root. This includes successful operations, validation failures, and internal server errors, which aids in debugging and monitoring.

### Exception Handling
All API and web view functions include `try...except` blocks to catch potential `sqlite3.Error` or general exceptions, ensuring the application returns appropriate HTTP status codes (e.g., 400, 404, 500) and informative error messages to the user.
\`\`\`
