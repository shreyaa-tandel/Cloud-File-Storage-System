
# Cloud File Storage System

A secure file storage web application built using Python, Flask, MySQL, HTML and CSS.

## Project Description

Cloud File Storage System allows users to register, log in, upload files, view their uploaded files, download files and delete files securely.

The current version stores files locally. AWS S3 integration is planned as the next development step.

## Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- Git and GitHub
- AWS S3 (planned)

## Features

- User Registration
- User Login and Logout
- Secure Password Hashing
- User Dashboard
- Upload Files
- View Uploaded Files
- Download Files
- Delete Files
- User-specific File Access

## Project Structure

```text
CloudFileStorageSystem/
│
├── app.py
├── database.py
├── requirements.txt
├── .env
├── .gitignore
│
├── uploads/
│
├── templates/
│
└── static/
    └── style.css
```

## Installation and Setup

1. Clone the repository:

   git clone https://github.com/shreyaa-tandel/Cloud-File-Storage-System.git

2. Open the project folder.

3. Create a virtual environment:

   py -m venv venv

4. Activate the environment:

   .\venv\Scripts\Activate.ps1

5. Install required libraries:

   py -m pip install -r requirements.txt

6. Create a MySQL database named:

   cloud_storage_db

7. Configure your database details and Flask secret key in the `.env` file.

8. Run the project:

   py app.py

9. Open in browser:

   http://127.0.0.1:5004

## Future Enhancement

- AWS S3 Cloud Storage Integration
- Improved File Security
- File Size and Type Validation

## Author

Shreyaa Tandel
