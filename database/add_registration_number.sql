-- Migration script to add registration_number field to existing database
-- This script adds the registration_number column without affecting existing data

USE student_system;

-- Add registration_number column to students table
ALTER TABLE students ADD COLUMN registration_number VARCHAR(30) UNIQUE AFTER student_id;

-- Add registration_number column to teachers table  
ALTER TABLE teachers ADD COLUMN registration_number VARCHAR(30) UNIQUE AFTER teacher_id;

-- Verify the columns were added
DESCRIBE students;
DESCRIBE teachers;

SELECT 'Migration completed successfully. Registration number columns added.' AS message;
