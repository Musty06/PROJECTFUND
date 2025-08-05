CREATE DATABASE IF NOT EXISTS projectdb;
USE projectdb;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) UNIQUE NOT NULL,
  password_hash VARCHAR(128) NOT NULL,
  role ENUM('admin','user') NOT NULL,
  active BOOLEAN DEFAULT TRUE
);

INSERT INTO users (username,password_hash,role) VALUES ('admin', 'admin', 'admin');

CREATE TABLE projects (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_topic VARCHAR(255) UNIQUE NOT NULL,
  student_id VARCHAR(50) UNIQUE NOT NULL,
  student_name VARCHAR(100) NOT NULL,
  passport_img VARCHAR(255),
  supervisor_name VARCHAR(100) NOT NULL,
  project_year YEAR NOT NULL
);
