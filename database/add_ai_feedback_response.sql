-- Migration script to add student response fields to ai_feedback table
-- This script adds the student_response and response_date columns without affecting existing data

USE student_system;

-- Add student_response column to ai_feedback table
ALTER TABLE ai_feedback ADD COLUMN student_response TEXT AFTER advice;

-- Add response_date column to ai_feedback table  
ALTER TABLE ai_feedback ADD COLUMN response_date TIMESTAMP NULL AFTER student_response;

-- Verify the columns were added
DESCRIBE ai_feedback;

SELECT 'Migration completed successfully. Student response columns added to ai_feedback table.' AS message;
