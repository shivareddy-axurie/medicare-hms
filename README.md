# Medicare Hospital Management System

A full-stack Hospital Management System built using HTML, CSS, JavaScript for the frontend, and Python (Flask) with MySQL for the backend.

## Features

- **User Authentication**: Separate login for patients, doctors, and admin
- **Patient Dashboard**: View doctors, book appointments, chat with doctors
- **Doctor Dashboard**: View appointments, chat with patients
- **Admin Dashboard**: Manage doctors, patients, and appointments
- **Real-time Chat**: Communication between doctors and patients
- **AI Chatbot**: Assists patients with symptoms and suggests appropriate doctors

## Tech Stack

- **Frontend**: HTML, CSS, JavaScript
- **Backend**: Python (Flask)
- **Database**: MySQL
- **Real-time Communication**: Flask-SocketIO

## Setup Instructions

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Set up MySQL database:
   ```
   mysql -u username -p < database/setup.sql
   ```
4. Configure database connection in `config.py`
5. Run the application:
   ```
   python app.py
   ```
6. Access the application at `http://localhost:5000`

## Default Users

### Admin
- Email: admin@medicare.com
- Password: admin123

### Doctors
1. Dr. Sarah Johnson (Cardiologist)
   - Email: sarah.johnson@medicare.com
   - Password: doctor123

2. Dr. Michael Chen (Neurologist)
   - Email: michael.chen@medicare.com
   - Password: doctor123

3. Dr. Emily Rodriguez (Pediatrician)
   - Email: emily.rodriguez@medicare.com
   - Password: doctor123

4. Dr. James Wilson (Orthopedic Surgeon)
   - Email: james.wilson@medicare.com
   - Password: doctor123

5. Dr. Priya Patel (Dermatologist)
   - Email: priya.patel@medicare.com
   - Password: doctor123

6. Dr. Robert Kim (Psychiatrist)
   - Email: robert.kim@medicare.com
   - Password: doctor123

7. Dr. Lisa Thompson (Gynecologist)
   - Email: lisa.thompson@medicare.com
   - Password: doctor123

## License

MIT
