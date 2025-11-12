-- Medicare Hospital Management System Database Setup

-- Drop database if exists
DROP DATABASE IF EXISTS medicare;

-- Create database
CREATE DATABASE medicare;

-- Use the database
USE medicare;

-- Create users table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('patient', 'doctor', 'admin') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create patients table
CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    age INT,
    gender ENUM('male', 'female', 'other'),
    phone VARCHAR(20),
    address TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Create doctors table
CREATE TABLE doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    specialization VARCHAR(100) NOT NULL,
    experience INT,
    age INT,
    education TEXT,
    availability TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Create appointments table
CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATE NOT NULL,
    appointment_time TIME NOT NULL,
    symptoms TEXT,
    status ENUM('pending', 'confirmed', 'completed', 'cancelled') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- Create messages table
CREATE TABLE messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    message TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_read BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Insert admin user
INSERT INTO users (name, email, password, role) VALUES 
('Admin', 'admin@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'admin');  -- Password: admin123

-- Insert doctor users
INSERT INTO users (name, email, password, role) VALUES 
('Dr. Sarah Johnson', 'sarah.johnson@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'doctor'),  -- Password: doctor123
('Dr. Michael Chen', 'michael.chen@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'doctor'),  -- Password: doctor123
('Dr. Emily Rodriguez', 'emily.rodriguez@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'doctor'),  -- Password: doctor123
('Dr. James Wilson', 'james.wilson@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'doctor'),  -- Password: doctor123
('Dr. Priya Patel', 'priya.patel@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'doctor'),  -- Password: doctor123
('Dr. Robert Kim', 'robert.kim@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'doctor'),  -- Password: doctor123
('Dr. Lisa Thompson', 'lisa.thompson@medicare.com', '$2b$12$tPJGhC1Yd0Yd4gW2TUZrS.hgj9xDFGdtkEZQiCWiYpMwX9ZgX0bPe', 'doctor');  -- Password: doctor123

-- Insert doctor details
INSERT INTO doctors (user_id, specialization, experience, age, education, availability) VALUES 
(2, 'Cardiologist', 15, 45, 'MD Cardiology, Harvard Medical School', 'Monday to Friday, 9:00 AM to 5:00 PM'),
(3, 'Neurologist', 12, 40, 'MD Neurology, Johns Hopkins University', 'Monday, Wednesday, Friday, 10:00 AM to 6:00 PM'),
(4, 'Pediatrician', 8, 35, 'MD Pediatrics, Stanford University', 'Tuesday, Thursday, Saturday, 9:00 AM to 4:00 PM'),
(5, 'Orthopedic Surgeon', 20, 50, 'MD Orthopedics, Yale University', 'Monday to Friday, 8:00 AM to 3:00 PM'),
(6, 'Dermatologist', 10, 38, 'MD Dermatology, University of California', 'Wednesday to Sunday, 11:00 AM to 7:00 PM'),
(7, 'Psychiatrist', 14, 42, 'MD Psychiatry, Columbia University', 'Monday, Tuesday, Thursday, 9:00 AM to 6:00 PM'),
(8, 'Gynecologist', 18, 47, 'MD Gynecology, University of Pennsylvania', 'Tuesday, Wednesday, Friday, 10:00 AM to 5:00 PM');
