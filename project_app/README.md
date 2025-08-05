Student Project Portal – Setup Guide (XAMPP + Flask)
This app is a Python-Flask web application for managing student project records with user login, image uploads, search, and admin tools.

⚙️ Requirements
Python 3.8+

XAMPP (for MySQL)

pip (Python package installer)

A browser

📦 Python Dependencies
Install these packages:

bash
Copy
Edit
pip install Flask Flask-SQLAlchemy Flask-Login Flask-WTF pillow
🗄️ MySQL Database Setup (Using XAMPP)
Launch XAMPP Control Panel

Start Apache and MySQL

Open phpMyAdmin

Visit: http://localhost/phpmyadmin

Create a new database named:

nginx
Copy
Edit
project_db
Import the SQL file:

Go to the Import tab

Choose the file: project_db.sql (provided separately)

Click Go

🧾 Database Tables
Your database (project_db) should now contain the following tables:

user – stores all users and roles

project – stores project details, including images

🗂️ Folder Structure
pgsql
Copy
Edit
project_app/
│
├── app.py
├── forms.py
├── utils.py
├── README.md
├── project_db.sql  ← [to be provided]
│
├── static/
│   └── uploads/     ← stores uploaded/compressed images
│
└── templates/
    ├── base.html
    ├── login.html
    ├── dashboard.html
    ├── add_user.html
    ├── add_project.html
    ├── search.html
    └── view_project.html
🚀 Running the App
Navigate to the app folder:

bash
Copy
Edit
cd C:\Users\Xcylla\Desktop\Musty\project_app
Start the Flask app:

bash
Copy
Edit
python app.py
Open your browser and go to:

cpp
Copy
Edit
http://127.0.0.1:5000
Login as admin:

pgsql
Copy
Edit
Username: admin
Password: admin
🔐 Roles & Permissions
Admin

Can add/delete users

Activate/deactivate accounts

Reset passwords

Add/edit/delete projects

User

Can only search/view project records

Can change their password if active

📸 Image Handling
Passport image upload supports:

Upload from PC

Auto-compression to .jpg under 50KB

Saved to static/uploads/

⚠️ Error Handling
All forms include validations

Student ID and Project Topic must be unique

Flash messages show success/errors

Unauthorized users are redirected

Safe password handling with hashing

🧑‍🔧 Notes
When moving online later:

Change DB connection string in app.py

Use a cloud DB (like PlanetScale, ClearDB, etc.)

Consider adding pagination later if you expect large datasets

✅ Let me know when you're ready for the project_db.sql file or the full ZIP packaging.