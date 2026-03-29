# CloudEduSolve - Cloud-Based Multi-Teacher Doubt Solver Platform

A comprehensive web application built with Flask that connects students with teachers for doubt solving. Students can submit their academic doubts with file attachments, and multiple teachers can provide responses.

## Features

### Student Module
- **Registration**: Register with name, email, phone, branch, and password
- **Login**: Secure login system
- **Submit Doubts**: Fill doubt forms with subject selection, description, and file uploads
- **View Doubts & Responses**: Track all submitted doubts and responses from teachers

### Teacher Module
- **Registration**: Register with name, email, phone, branch, subject specialization, and password
- **Login**: Secure login system
- **View Doubts**: See doubts posted by students in their subject area
- **Respond to Doubts**: Provide detailed responses with file attachments
- **Response History**: View all submitted responses

## Tech Stack
- **Backend**: Flask (Python)
- **Database**: MySQL
- **Frontend**: HTML, CSS, JavaScript
- **File Upload**: Support for images (PNG, JPG, GIF) and documents (PDF, DOC, TXT)

## Project Structure
```
CloudEduSolve/
├── app.py                 # Main Flask application
├── database_schema.sql   # MySQL database schema
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── static/
│   ├── css/
│   │   └── style.css    # Main stylesheet
│   ├── js/
│   │   └── main.js      # JavaScript functions
│   └── uploads/         # Uploaded files directory
└── templates/
    ├── base.html        # Base template
    ├── index.html       # Home page
    ├── login.html       # Login page
    ├── register.html    # Registration page
    ├── student_dashboard.html
    ├── student_my_doubts.html
    ├── teacher_dashboard.html
    └── teacher_responses.html
```

## Setup Instructions

### 1. Install MySQL
- Download and install MySQL Server from [mysql.com](https://dev.mysql.com/downloads/mysql/)
- During installation, set root password (remember it for later)
- Start MySQL service

### 2. Create Database
```sql
-- Open MySQL command line or MySQL Workbench
-- Run the following commands:

CREATE DATABASE cloudedusolve;
USE cloudedusolve;

-- Run the contents of database_schema.sql
-- You can copy and paste from database_schema.sql file
```

### 3. Install Python Dependencies
```bash
pip install Flask Flask-MySQLdb mysqlclient
```

### 4. Configure Database Connection
Edit `app.py` and update the MySQL configuration:
```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'your_password_here'
app.config['MYSQL_DB'] = 'cloudedusolve'
```

### 5. Run the Application
```bash
python app.py
```

### 6. Access the Application
Open your browser and navigate to:
```
http://localhost:5000
```

## Usage Guide

### For Students
1. Click "Register" and select "Student" option
2. Fill in your details and create an account
3. Login with your credentials
4. Click "Submit New Doubt" to ask a question
5. Select subject, write description, and attach files if needed
6. View responses from teachers in "My Doubts" section

### For Teachers
1. Click "Register" and select "Teacher" option
2. Fill in your details with your subject specialization
3. Login with your credentials
4. View student doubts in your subject area on the dashboard
5. Click "Add Response" to provide answers
6. Track your responses in "My Responses" section

## File Upload Requirements
- **Maximum file size**: 16MB
- **Supported formats**: 
  - Images: PNG, JPG, GIF
  - Documents: PDF, DOC, DOCX
  - Text: TXT

## Security Notes
- Change the `secret_key` in `app.py` for production use
- Update MySQL password before deployment
- Implement proper file validation in production

## License
This project is open source and available for educational purposes.
