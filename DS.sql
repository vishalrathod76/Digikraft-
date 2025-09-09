USE digikraft;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fullname VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    dob DATE,
    password VARCHAR(255) NOT NULL
);
SHOW TABLES;
DESCRIBE users;

USE digikraft;
SELECT * FROM users;


CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  fullname VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  phone VARCHAR(15),
  dob DATE,
  password VARCHAR(255) NOT NULL
);


CREATE TABLE documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_email VARCHAR(255),
    filename VARCHAR(255),
    filepath VARCHAR(255),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
SELECT * FROM users;
SELECT * FROM documents;
DELETE FROM documents WHERE id=12;



