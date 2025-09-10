import os
from datetime import datetime
from typing import Optional

from flask import Flask, render_template, redirect, url_for, request, flash, abort, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

# ----------------------------------------------------------------------------
# App setup
# ----------------------------------------------------------------------------

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
DEFAULT_THEME = "light"
AVAILABLE_THEMES = ["light", "dark", "emerald"]
RESET_TOKEN_EXP_SECS = 3600


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder=".",            # serve existing root assets (style.css, styles.css, icon.png)
        static_url_path="/static",
        instance_relative_config=True,
    )

    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    upload_dir = os.path.join(app.instance_path, "uploads")
    os.makedirs(upload_dir, exist_ok=True)

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key-change-me"),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "DATABASE_URL",
            f"sqlite:///{os.path.join(app.instance_path, 'app.db')}",
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=upload_dir,
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,  # 5 MB
        SECURITY_SALT=os.environ.get("SECURITY_SALT", "change-this-salt"),
    )

    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()
        _maybe_seed_admin()

    register_routes(app)

    # Asset route for uploaded files
    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename: str):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    # Template helpers
    @app.context_processor
    def inject_helpers():
        def avatar_url(user: "User") -> str:
            if user and user.avatar_filename:
                return url_for("uploaded_file", filename=user.avatar_filename)
            return url_for("static", filename="icon.png")

        def theme_class() -> str:
            if current_user.is_authenticated and current_user.theme:
                return current_user.theme
            return DEFAULT_THEME

        return {"avatar_url": avatar_url, "theme_class": theme_class, "AVAILABLE_THEMES": AVAILABLE_THEMES}

    return app

# ----------------------------------------------------------------------------
# Extensions
# ----------------------------------------------------------------------------

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "login"

# ----------------------------------------------------------------------------
# Models
# ----------------------------------------------------------------------------

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user", nullable=False)  # 'user' or 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    avatar_filename = db.Column(db.String(255), nullable=True)
    theme = db.Column(db.String(32), default=DEFAULT_THEME, nullable=False)

    posts = db.relationship("Post", backref="author", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

# ----------------------------------------------------------------------------
# Login manager
# ----------------------------------------------------------------------------

@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))

# ----------------------------------------------------------------------------
# Utils
# ----------------------------------------------------------------------------

def can_manage_post(user: User, post: Post) -> bool:
    if not user.is_authenticated:
        return False
    return user.is_admin or post.author_id == user.id


def _maybe_seed_admin() -> None:
    admin_email = os.environ.get("ADMIN_EMAIL")
    admin_password = os.environ.get("ADMIN_PASSWORD")
    admin_name = os.environ.get("ADMIN_NAME", "Admin")
    if not admin_email or not admin_password:
        # Skip seeding if creds not provided; keep DB clean.
        return

    existing = User.query.filter_by(email=admin_email).first()
    if existing:
        return

    admin = User(email=admin_email, name=admin_name, role="admin")
    admin.set_password(admin_password)
    db.session.add(admin)
    db.session.commit()


def _save_avatar(file_storage) -> Optional[str]:
    if not file_storage or not getattr(file_storage, 'filename', None):
        return None
    filename = file_storage.filename
    if "." not in filename:
        return None
    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return None
    safe = secure_filename(filename)
    # Prefix with user id timestamp to avoid collisions
    unique_name = f"{int(datetime.utcnow().timestamp())}_{safe}"
    path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file_storage.save(path)
    return unique_name


def _serializer(app: Flask) -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt=app.config["SECURITY_SALT"]) 

# ----------------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------------


def register_routes(app: Flask) -> None:
    @app.route("/")
    def index():
        posts = Post.query.order_by(Post.created_at.desc()).all()
        return render_template("index.html", posts=posts)

    # -------------------- Auth --------------------
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not name or not email or not password:
                flash("All fields are required.", "error")
            elif User.query.filter_by(email=email).first():
                flash("Email already registered.", "error")
            else:
                user = User(name=name, email=email)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash("Registration successful. Please log in.", "success")
                return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(password):
                login_user(user)
                flash("Logged in successfully.", "success")
                next_url = request.args.get("next") or url_for("index")
                return redirect(next_url)
            flash("Invalid credentials.", "error")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "success")
        return redirect(url_for("index"))

    # Forgot / Reset password
    @app.route("/forgot", methods=["GET", "POST"])
    def forgot_password():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            user = User.query.filter_by(email=email).first()
            if user:
                serializer = _serializer(app)
                token = serializer.dumps({"uid": user.id})
                reset_url = url_for("reset_password", token=token, _external=True)
                # In a real app, send email here. We'll display the link for now.
                flash(f"Reset link: {reset_url}", "success")
            else:
                flash("If that email exists, a reset link was generated.", "success")
            return redirect(url_for("forgot_password"))
        return render_template("forgot_password.html")

    @app.route("/reset/<token>", methods=["GET", "POST"])
    def reset_password(token: str):
        serializer = _serializer(app)
        data = None
        try:
            data = serializer.loads(token, max_age=RESET_TOKEN_EXP_SECS)
        except SignatureExpired:
            flash("Reset link expired. Please request a new one.", "error")
            return redirect(url_for("forgot_password"))
        except BadSignature:
            flash("Invalid reset link.", "error")
            return redirect(url_for("forgot_password"))

        user = db.session.get(User, int(data.get("uid"))) if data else None
        if not user:
            flash("Invalid user.", "error")
            return redirect(url_for("forgot_password"))

        if request.method == "POST":
            password = request.form.get("password", "")
            confirm = request.form.get("confirm", "")
            if not password or password != confirm:
                flash("Passwords do not match.", "error")
            else:
                user.set_password(password)
                db.session.commit()
                flash("Password updated. Please log in.", "success")
                return redirect(url_for("login"))
        return render_template("reset_password.html")

    # -------------------- Posts --------------------
    @app.route("/posts/new", methods=["GET", "POST"])
    @login_required
    def create_post():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            body = request.form.get("body", "").strip()
            if not title or not body:
                flash("Title and content are required.", "error")
            else:
                post = Post(title=title, body=body, author_id=current_user.id)
                db.session.add(post)
                db.session.commit()
                flash("Post created.", "success")
                return redirect(url_for("index"))
        return render_template("post_form.html", action="Create")

    @app.route("/posts/<int:post_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_post(post_id: int):
        post = db.session.get(Post, post_id)
        if not post:
            abort(404)
        if not can_manage_post(current_user, post):
            abort(403)
        if request.method == "POST":
            title = request.form.get("title", "")
            body = request.form.get("body", "")
            if not title or not body:
                flash("Title and content are required.", "error")
            else:
                post.title = title
                post.body = body
                db.session.commit()
                flash("Post updated.", "success")
                return redirect(url_for("index"))
        return render_template("post_form.html", action="Update", post=post)

    @app.route("/posts/<int:post_id>/delete", methods=["POST"])
    @login_required
    def delete_post(post_id: int):
        post = db.session.get(Post, post_id)
        if not post:
            abort(404)
        if not can_manage_post(current_user, post):
            abort(403)
        db.session.delete(post)
        db.session.commit()
        flash("Post deleted.", "success")
        return redirect(url_for("index"))

    # -------------------- Profile & Theme --------------------
    @app.route("/profile", methods=["GET", "POST"])
    @login_required
    def my_profile():
        if request.method == "POST":
            updated = False
            # Theme update
            chosen_theme = request.form.get("theme")
            if chosen_theme and chosen_theme in AVAILABLE_THEMES and chosen_theme != current_user.theme:
                current_user.theme = chosen_theme
                updated = True
            # Avatar upload
            file = request.files.get("avatar")
            saved = _save_avatar(file)
            if saved:
                current_user.avatar_filename = saved
                updated = True
            
            if updated:
                db.session.commit()
                flash("Profile updated.", "success")
            return redirect(url_for("my_profile"))
        return render_template("profile.html")

    @app.route("/u/<int:user_id>")
    def user_posts(user_id: int):
        user = db.session.get(User, user_id)
        if not user:
            abort(404)
        posts = Post.query.filter_by(author_id=user.id).order_by(Post.created_at.desc()).all()
        return render_template("user_posts.html", user=user, posts=posts)


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
