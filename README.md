# Flask Notes API 📝

A full-stack Note-Taking application featuring a RESTful API, secure JWT authentication, and interactive Swagger documentation. Deployed live on PythonAnywhere.

**Live Demo:** [https://raosaab.pythonanywhere.com](https://raosaab.pythonanywhere.com)  
**API Documentation:** [https://raosaab.pythonanywhere.com/apidocs](https://raosaab.pythonanywhere.com/apidocs)

## 🚀 Features

* **User Authentication:** Secure Sign-up and Login using JWT (JSON Web Tokens).
* **RESTful API:** Complete CRUD operations (Create, Read, Delete) for notes.
* **Interactive Documentation:** Integrated Swagger UI for testing endpoints directly in the browser.
* **Database:** Persistent storage using SQLite and SQLAlchemy ORM.
* **Security:** Password hashing with Werkzeug and Token-based protection for API routes.

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Database:** SQLite, SQLAlchemy
* **Authentication:** Flask-JWT-Extended
* **Documentation:** Flasgger (Swagger UI)
* **Deployment:** PythonAnywhere

## 🔌 API Endpoints

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/token` | Login & Get Access Token | ❌ |
| `GET` | `/api/notes` | Get all user notes | ✅ (Bearer Token) |
| `POST` | `/api/notes` | Create a new note | ✅ (Bearer Token) |
| `DELETE` | `/api/notes/<id>` | Delete a specific note | ✅ (Bearer Token) |

## ⚙️ Installation & Setup

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/raosaab/flask-notes-api.git](https://github.com/raosaab/flask-notes-api.git)
    cd flask-notes-api
    ```

2.  **Create a Virtual Environment**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Application**
    ```bash
    python app.py
    ```

5.  **Visit the App**
    * Website: `http://127.0.0.1:5000`
    * Swagger Docs: `http://127.0.0.1:5000/apidocs`

---
*Built by Nabeel Raza as part of a Backend Engineering Portfolio.*
