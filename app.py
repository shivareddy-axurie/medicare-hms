from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
import mysql.connector
import bcrypt
from config import Config
import os
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
socketio = SocketIO(app, cors_allowed_origins="*")

# Database connection
def get_db_connection():
    conn = mysql.connector.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DB']
    )
    return conn

# User authentication
def authenticate_user(email, password):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if user and bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        return user
    return None

# Check if user is logged in
def is_logged_in():
    return 'user_id' in session

# Get current user
def get_current_user():
    if 'user_id' in session:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE id = %s', (session['user_id'],))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    return None

# Routes
@app.route('/')
def index():
    if is_logged_in():
        user = get_current_user()
        if user['role'] == 'patient':
            return redirect(url_for('patient_dashboard'))
        elif user['role'] == 'doctor':
            return redirect(url_for('doctor_dashboard'))
        elif user['role'] == 'admin':
            return redirect(url_for('admin_dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = authenticate_user(email, password)
        
        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']
            
            if user['role'] == 'patient':
                return redirect(url_for('patient_dashboard'))
            elif user['role'] == 'doctor':
                return redirect(url_for('doctor_dashboard'))
            elif user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        age = request.form['age']
        gender = request.form['gender']
        phone = request.form['phone']
        
        # Check if email already exists
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            flash('Email already exists', 'danger')
            cursor.close()
            conn.close()
            return render_template('register.html')
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Insert user
        cursor.execute('INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)',
                      (name, email, hashed_password.decode('utf-8'), 'patient'))
        user_id = cursor.lastrowid
        
        # Insert patient details
        cursor.execute('INSERT INTO patients (user_id, age, gender, phone) VALUES (%s, %s, %s, %s)',
                      (user_id, age, gender, phone))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/patient/dashboard')
def patient_dashboard():
    if not is_logged_in() or session['role'] != 'patient':
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    # Get patient details
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM patients WHERE user_id = %s', (user['id'],))
    patient = cursor.fetchone()
    
    # Get all doctors
    cursor.execute('''
        SELECT d.*, u.name, u.email 
        FROM doctors d 
        JOIN users u ON d.user_id = u.id
    ''')
    doctors = cursor.fetchall()
    
    # Get patient appointments
    cursor.execute('''
        SELECT a.*, d.specialization, u.name as doctor_name 
        FROM appointments a 
        JOIN doctors d ON a.doctor_id = d.id 
        JOIN users u ON d.user_id = u.id 
        WHERE a.patient_id = %s
        ORDER BY a.appointment_date, a.appointment_time
    ''', (patient['id'],))
    appointments = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('patient_dashboard.html', user=user, patient=patient, doctors=doctors, appointments=appointments)

@app.route('/doctor/dashboard')
def doctor_dashboard():
    if not is_logged_in() or session['role'] != 'doctor':
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    # Get doctor details
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM doctors WHERE user_id = %s', (user['id'],))
    doctor = cursor.fetchone()
    
    # Get doctor appointments
    cursor.execute('''
        SELECT a.*, p.*, u.name as patient_name, u.email as patient_email 
        FROM appointments a 
        JOIN patients p ON a.patient_id = p.id 
        JOIN users u ON p.user_id = u.id 
        WHERE a.doctor_id = %s
        ORDER BY a.appointment_date, a.appointment_time
    ''', (doctor['id'],))
    appointments = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('doctor_dashboard.html', user=user, doctor=doctor, appointments=appointments)

@app.route('/admin/dashboard')
def admin_dashboard():
    if not is_logged_in() or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    # Get stats
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute('SELECT COUNT(*) as doctor_count FROM doctors')
    doctor_count = cursor.fetchone()['doctor_count']
    
    cursor.execute('SELECT COUNT(*) as patient_count FROM patients')
    patient_count = cursor.fetchone()['patient_count']
    
    cursor.execute('SELECT COUNT(*) as appointment_count FROM appointments')
    appointment_count = cursor.fetchone()['appointment_count']
    
    # Get all doctors
    cursor.execute('''
        SELECT d.*, u.name, u.email 
        FROM doctors d 
        JOIN users u ON d.user_id = u.id
    ''')
    doctors = cursor.fetchall()
    
    # Get all patients
    cursor.execute('''
        SELECT p.*, u.name, u.email 
        FROM patients p 
        JOIN users u ON p.user_id = u.id
    ''')
    patients = cursor.fetchall()
    
    # Get all appointments
    cursor.execute('''
        SELECT a.*, 
               p.id as patient_id, 
               d.id as doctor_id,
               pu.name as patient_name, 
               du.name as doctor_name 
        FROM appointments a 
        JOIN patients p ON a.patient_id = p.id 
        JOIN doctors d ON a.doctor_id = d.id 
        JOIN users pu ON p.user_id = pu.id 
        JOIN users du ON d.user_id = du.id
        ORDER BY a.appointment_date, a.appointment_time
    ''')
    appointments = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('admin_dashboard.html', 
                          user=user, 
                          doctor_count=doctor_count, 
                          patient_count=patient_count, 
                          appointment_count=appointment_count,
                          doctors=doctors,
                          patients=patients,
                          appointments=appointments)

@app.route('/book_appointment', methods=['GET', 'POST'])
def book_appointment():
    if not is_logged_in() or session['role'] != 'patient':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        doctor_id = request.form['doctor_id']
        appointment_date = request.form['appointment_date']
        appointment_time = request.form['appointment_time']
        symptoms = request.form['symptoms']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get patient ID
        cursor.execute('SELECT id FROM patients WHERE user_id = %s', (session['user_id'],))
        patient = cursor.fetchone()
        
        # Insert appointment
        cursor.execute('''
            INSERT INTO appointments 
            (patient_id, doctor_id, appointment_date, appointment_time, symptoms, status) 
            VALUES (%s, %s, %s, %s, %s, 'pending')
        ''', (patient['id'], doctor_id, appointment_date, appointment_time, symptoms))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('patient_dashboard'))
    
    doctor_id = request.args.get('doctor_id')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT d.*, u.name 
        FROM doctors d 
        JOIN users u ON d.user_id = u.id 
        WHERE d.id = %s
    ''', (doctor_id,))
    doctor = cursor.fetchone()
    cursor.close()
    conn.close()
    
    return render_template('book_appointment.html', doctor=doctor)

@app.route('/update_appointment/<int:appointment_id>', methods=['POST'])
def update_appointment(appointment_id):
    if not is_logged_in():
        return redirect(url_for('login'))
    
    status = request.form['status']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE appointments SET status = %s WHERE id = %s', (status, appointment_id))
    conn.commit()
    cursor.close()
    conn.close()
    
    flash('Appointment updated successfully!', 'success')
    
    if session['role'] == 'patient':
        return redirect(url_for('patient_dashboard'))
    elif session['role'] == 'doctor':
        return redirect(url_for('doctor_dashboard'))
    else:
        return redirect(url_for('admin_dashboard'))

@app.route('/chat/<int:receiver_id>')
def chat(receiver_id):
    if not is_logged_in():
        return redirect(url_for('login'))
    
    user = get_current_user()
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM users WHERE id = %s', (receiver_id,))
    receiver = cursor.fetchone()
    
    # Get chat history
    cursor.execute('''
        SELECT m.*, 
               su.name as sender_name, 
               ru.name as receiver_name 
        FROM messages m 
        JOIN users su ON m.sender_id = su.id 
        JOIN users ru ON m.receiver_id = ru.id 
        WHERE (m.sender_id = %s AND m.receiver_id = %s) 
           OR (m.sender_id = %s AND m.receiver_id = %s) 
        ORDER BY m.timestamp
    ''', (user['id'], receiver_id, receiver_id, user['id']))
    messages = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('chat.html', user=user, receiver=receiver, messages=messages)

# SocketIO events
@socketio.on('join')
def on_join(data):
    room = data['room']
    join_room(room)

@socketio.on('leave')
def on_leave(data):
    room = data['room']
    leave_room(room)

@socketio.on('send_message')
def on_send_message(data):
    sender_id = data['sender_id']
    receiver_id = data['receiver_id']
    message = data['message']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO messages (sender_id, receiver_id, message) 
        VALUES (%s, %s, %s)
    ''', (sender_id, receiver_id, message))
    conn.commit()
    cursor.close()
    conn.close()
    
    # Create a unique room name for the chat
    room = f"chat_{min(sender_id, receiver_id)}_{max(sender_id, receiver_id)}"
    
    # Emit the message to the room
    emit('receive_message', {
        'sender_id': sender_id,
        'receiver_id': receiver_id,
        'message': message,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }, room=room)

# Chatbot API
@app.route('/api/chatbot', methods=['POST'])
def chatbot_api():
    data = request.json
    user_message = data['message']
    
    # Simple rule-based chatbot
    response = ""
    
    # Check for symptoms
    if any(word in user_message.lower() for word in ['heart', 'chest pain', 'palpitations']):
        response = "Based on your symptoms, I recommend consulting with a Cardiologist. Would you like to book an appointment with Dr. Sarah Johnson?"
    
    elif any(word in user_message.lower() for word in ['headache', 'migraine', 'dizziness', 'numbness']):
        response = "Based on your symptoms, I recommend consulting with a Neurologist. Would you like to book an appointment with Dr. Michael Chen?"
    
    elif any(word in user_message.lower() for word in ['child', 'baby', 'infant', 'kid']):
        response = "For pediatric concerns, I recommend consulting with Dr. Emily Rodriguez. Would you like to book an appointment?"
    
    elif any(word in user_message.lower() for word in ['bone', 'joint', 'fracture', 'sprain']):
        response = "Based on your symptoms, I recommend consulting with an Orthopedic Surgeon. Would you like to book an appointment with Dr. James Wilson?"
    
    elif any(word in user_message.lower() for word in ['skin', 'rash', 'acne', 'itch']):
        response = "For skin-related concerns, I recommend consulting with a Dermatologist. Would you like to book an appointment with Dr. Priya Patel?"
    
    elif any(word in user_message.lower() for word in ['anxiety', 'depression', 'stress', 'mental']):
        response = "For mental health concerns, I recommend consulting with a Psychiatrist. Would you like to book an appointment with Dr. Robert Kim?"
    
    elif any(word in user_message.lower() for word in ['pregnancy', 'period', 'menstrual', 'gynecological']):
        response = "For women's health concerns, I recommend consulting with a Gynecologist. Would you like to book an appointment with Dr. Lisa Thompson?"
    
    # Check for hospital information
    elif any(word in user_message.lower() for word in ['timing', 'hours', 'open']):
        response = "Medicare Hospital is open 24/7 for emergencies. Outpatient departments are open from 9:00 AM to 8:00 PM, Monday to Saturday."
    
    elif any(word in user_message.lower() for word in ['contact', 'phone', 'email']):
        response = "You can contact Medicare Hospital at: Phone: +1-800-MEDICARE, Email: info@medicare.com"
    
    elif any(word in user_message.lower() for word in ['location', 'address', 'directions']):
        response = "Medicare Hospital is located at 123 Health Avenue, Medical District, City, State, ZIP. We are near the Central Park and accessible via public transportation."
    
    # Default response
    else:
        response = "How can I assist you with your health concerns today? You can ask me about symptoms, hospital timings, or how to book an appointment."
    
    return jsonify({'response': response})

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
