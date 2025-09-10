# 🌍 Full-Stack Travel Blog Website

A modern, responsive travel blog website built with both Flask (Python) and Express.js (Node.js) backends, featuring user authentication, post management, and a beautiful UI for sharing travel experiences.

## ✨ Features

### 🔐 User Authentication
- User registration and login
- Password reset functionality
- Session management
- Role-based access (User/Admin)
- Secure password hashing

### 📝 Blog Management
- Create, edit, and delete blog posts
- Rich text content support
- Post author attribution
- Timestamp tracking
- Admin moderation capabilities

### 🎨 User Experience
- Responsive design for all devices
- Multiple theme support (Light, Dark, Emerald)
- User profile management
- Avatar upload functionality
- Modern, clean UI design

### ��️ Database
- SQLite database for development
- User and post data persistence
- Database migrations support
- Admin user seeding

## 🛠️ Technology Stack

### Backend Options
- **Flask (Python)**: `app.py` - Full-featured Python backend
- **Express.js (Node.js)**: `server.js` - JavaScript backend with API endpoints

### Frontend
- **HTML5** with semantic markup
- **CSS3** with modern styling
- **JavaScript** for interactive features
- **Responsive Design** for mobile compatibility

### Database
- **SQLite** for data persistence
- **SQLAlchemy** (Flask) / **better-sqlite3** (Node.js)

### Additional Libraries
- **Flask-Login** for session management
- **bcryptjs** for password hashing
- **express-session** for Node.js sessions
- **CORS** support for cross-origin requests

## 🚀 Getting Started

### Prerequisites
- Python 3.8+ (for Flask backend)
- Node.js 14+ (for Express.js backend)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Full-Stack-Travel-Blog-Website
   ```

2. **Choose your backend and install dependencies**

   **For Flask (Python) backend:**
   ```bash
   pip install -r requirements.txt
   ```

   **For Express.js (Node.js) backend:**
   ```bash
   npm install
   ```

### Running the Application

#### Flask Backend
```bash
python app.py
```
The Flask application will run on `http://127.0.0.1:5000`

#### Express.js Backend
```bash
node server.js
```
The Express.js application will run on `http://localhost:3000`

### Default Admin Credentials
- **Username**: `admin`
- **Password**: `admin123`

## 📁 Project Structure

```
Full-Stack-Travel-Blog-Website/
├── 📄 app.py # Flask backend application
├── 📄 server.js # Express.js backend application
├── 📄 db.js # Database configuration (Node.js)
├── 📄 requirements.txt # Python dependencies
├── 📄 package.json # Node.js dependencies
├── 📄 package-lock.json # Node.js dependency lock file
├── 📁 templates/ # Flask HTML templates
│ ├── base.html
│ ├── index.html
│ ├── login.html
│ ├── register.html
│ ├── profile.html
│ ├── post_form.html
│ ├── user_posts.html
│ ├── forgot_password.html
│ └── reset_password.html
├── 📁 instance/ # Flask instance folder
│ ├── app.db # SQLite database
│ └── uploads/ # User uploaded files
├── 📁 scripts/ # Database migration scripts
│ └── migrate_sqlite.py
├── 📄 Index.html # Main homepage
├── 📄 blog.html # Blog page
├── 📄 about.html # About page
├── 📄 contact.html # Contact page
├── 📄 styles.css # Main stylesheet
├── 📄 style.css # Additional styles
├── 📄 script.js # Frontend JavaScript
├── 📄 blog.js # Blog-specific JavaScript
├── 📄 icon.png # Site icon
├── 📄 ireland.jpg # Ireland image
└── 📄 README.md # This file


## �� Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///instance/app.db
SECURITY_SALT=your-security-salt-here
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=your-admin-password
ADMIN_NAME=Admin

# Express.js Configuration
PORT=3000
SESSION_SECRET=your-session-secret-here
```

### Database Setup

The application automatically creates the database and tables on first run. For manual database setup:

```bash
python scripts/migrate_sqlite.py
```

## 🎯 API Endpoints (Express.js Backend)

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/me` - Get current user

### Posts
- `GET /api/posts` - Get all posts
- `POST /api/posts` - Create new post (authenticated)
- `PUT /api/posts/:id` - Update post (owner/admin)
- `DELETE /api/posts/:id` - Delete post (owner/admin)

## �� Customization

### Themes
The application supports multiple themes:
- **Light**: Default light theme
- **Dark**: Dark mode theme
- **Emerald**: Green accent theme

Users can change themes in their profile settings.

### Styling
- Modify `styles.css` for global styles
- Update `style.css` for additional customizations
- Theme-specific styles are handled dynamically

## 🔒 Security Features

- Password hashing with bcrypt
- Session-based authentication
- CSRF protection
- File upload validation
- SQL injection prevention
- XSS protection

## 📱 Responsive Design

The website is fully responsive and works on:
- Desktop computers
- Tablets
- Mobile phones
- Various screen sizes

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🆘 Support

If you encounter any issues or have questions:

1. Check the existing issues in the repository
2. Create a new issue with detailed information
3. Include error messages and steps to reproduce

## 🚀 Deployment

### Flask Application
- Deploy to platforms like Heroku, DigitalOcean, or AWS
- Set environment variables for production
- Use a production WSGI server like Gunicorn

### Express.js Application
- Deploy to platforms like Heroku, Vercel, or AWS
- Set production environment variables
- Use PM2 for process management

## 📈 Future Enhancements

- [ ] Email notifications for password reset
- [ ] Image upload for blog posts
- [ ] Comment system
- [ ] Search functionality
- [ ] Social media integration
- [ ] Multi-language support
- [ ] Advanced admin dashboard
- [ ] API rate limiting
- [ ] Caching implementation

---

**Happy Traveling! 🌍✈️**

*Share your adventures and inspire others to explore the world.*