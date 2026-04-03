from flask import (
    Flask,
    request,
    render_template,
    session,
    flash,
    get_flashed_messages,
    url_for,
    redirect,
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    UserMixin,
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash
from flasgger import Swagger
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
)

app = Flask(__name__)

# Define the Swagger Configuration
swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "My Flask API",
        "description": "API for Notes App",
        "version": "1.0.0"
    },
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Enter your token with the word 'Bearer ' before it. Example: 'Bearer eyJhbGciOi...'"
        }
    }
}

# Initialize Swagger with this config
Swagger(app, template=swagger_template)
app.config['SECRET_KEY'] = 'jaanioye'
app.config["JWT_SECRET_KEY"] = "super-secret-key-for-api"
jwt = JWTManager(app)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///notes.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


db = SQLAlchemy(app)


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    user_notes = db.relationship("Notes", backref="author", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Notes(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    all_notes = current_user.user_notes
    if request.method == "POST":
        note_content = request.form.get("content")

        if note_content:
            new_note = Notes(text=note_content, user_id=current_user.id)

            db.session.add(new_note)
            db.session.commit()
        return redirect(url_for("index"))
    return render_template("index.html", notes=all_notes)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        user_exists = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()

        if user_exists:
            flash("Already Created Account found! Login", category="danger")
            return render_template("signup.html")

        new_user = User(username=username, email=email)
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user:
            if user.check_password(password):
                login_user(user)
                flash("Logged in Successfully", category="success")
                return redirect(url_for("index"))
            else:
                flash("Invalid Credentials!", category="danger")
        else:
            flash("Sign up first!", category="danger")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/update/<int:id>", methods=["GET", "POST"])
def update(id):
    note_to_update = db.get_or_404(Notes, id)

    if current_user.id != note_to_update.user_id:
        return "You don't have permission to edit this!"

    if request.method == "POST":
        note_to_update.text = request.form.get("updated_content")
        db.session.commit()

        return redirect(url_for("index"))
    return render_template("update.html", note=note_to_update)


@app.route("/delete/<int:id>")
@login_required
def delete(id):
    note_to_delete = db.get_or_404(Notes, id)
    if note_to_delete.user_id != current_user.id:
        flash("You don't have permission to delete this!", category="danger")
        return redirect(url_for("index"))

    db.session.delete(note_to_delete)
    db.session.commit()
    flash("Note deleted successfully!", category="success")
    return redirect(url_for("index"))


# ------------------------------------------------
# API ROUTES
# ------------------------------------------------

# ------------------------------------------------
# JWT AUTHENTICATION ROUTES
# ------------------------------------------------


@app.route("/api/token", methods=["POST"])
def create_token():
    """
    User Login (Get Token)
    ---
    tags:
      - Authentication
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: John
            password:
              type: string
              example: password123
    responses:
      200:
        description: Login successful
        schema:
          type: object
          properties:
            access_token:
              type: string
      401:
        description: Bad email or password
    """
    # 1. Get username/password from JSON
    username = request.json.get("username", None)
    password = request.json.get("password", None)

    # 2. Check the Database
    user = User.query.filter_by(username=username).first()

    # 3. Verify Password (using your check_password_hash function)
    if not user or not check_password_hash(user.password_hash, password):
        return {"error": "Bad email or password"}, 401

    # 4. Create the Token (The Passport)
    # We store the user.id inside the token so we know who it is later
    access_token = create_access_token(identity=str(user.id))

    return {"access_token": access_token}


# 1. READ (GET) - Brings you the list
@app.route("/api/notes", methods=["GET"])
@jwt_required()
def get_notes_json():
    """
    Get All Notes
    ---
    tags:
      - Notes API
    security:
      - Bearer: []
    responses:
      200:
        description: A list of notes
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
              content:
                type: string
    """
    current_user_id = get_jwt_identity() 
    user_notes = Notes.query.filter_by(user_id=current_user_id).all()
    
    notes_list = []
    for note in user_notes:
        notes_list.append({"id": note.id, "content": note.text}) 
        
    return {"notes": notes_list}


# 2. CREATE (POST) - Saves a new note
@app.route("/api/notes", methods=["POST"])
@jwt_required()
def add_note_api():
    """
    Create a New Note
    ---
    tags:
      - Notes API
    security:
      - Bearer: []
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            content:
              type: string
              example: Buy milk and eggs
    responses:
      201:
        description: Note created successfully
      400:
        description: No content provided
    """
    data = request.get_json()
    note_content = data.get("content")
    current_user_id = get_jwt_identity()
    if not note_content:
        return {"error": "Note cannot be empty"}, 400

    # Create and Save
    new_note = Notes(text=note_content, user_id=int(current_user_id))
    db.session.add(new_note)
    db.session.commit()

    return {"message": "Note created successfully!", "id": new_note.id}, 201


# 3. Delete (delete) - Deletes an existing note
@app.route("/api/notes/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_note_api(id):
    """
    Delete a Note
    ---
    tags:
      - Notes API
    security:
      - Bearer: []
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID of the note to delete
    responses:
      200:
        description: Note deleted
      403:
        description: Not your note!
      404:
        description: Note not found
    """
    current_user_id = get_jwt_identity()
    note_to_delete = Notes.query.get(id)

    if not note_to_delete:
        return {"error": "Note not found!"}, 404

    if note_to_delete.user_id != int(current_user_id):
        return {"error": "You don't have permission to delete this note!"}, 403

    db.session.delete(note_to_delete)
    db.session.commit()
    return {"message": "Note deleted successfully!"}, 200


@app.route("/api/notes/<int:id>", methods=["PUT"])
@jwt_required()
def update_note_api(id):
    note_to_update = Notes.query.get(id)
    current_user_id = get_jwt_identity()

    # 1. FIX: Check if note exists BEFORE checking ownership
    if note_to_update is None:
        return {"error": "Note not found"}, 404

    # 2. Check Ownership
    if note_to_update.user_id != int(current_user_id):
        return {"error": "Don't have permission to edit this note!"}, 403

    data = request.get_json()
    updated_note = data.get("content")

    # 3. Validation
    if not updated_note:
        # Tweak: Use 400 (Bad Request) for bad input.
        # 401 is usually for "You are not logged in".
        return {"error": "Invalid Input!"}, 400

    note_to_update.text = updated_note  # (Or .data, depending on your DB model)
    db.session.commit()

    # Tweak: Use 200 (OK) for updates. 201 (Created) is for new things.
    return {"message": "Note updated Successfully!"}, 200


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Database created!")
    app.run(debug=True)
