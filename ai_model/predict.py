"""
AI Module for Student Performance Prediction
Phase 1: Rule-Based AI
"""

class StudentRiskPredictor:
    """
    Rule-based AI predictor for student academic risk assessment
    """
    
    def __init__(self):
        # Risk thresholds (configurable)
        self.attendance_threshold_low = 50
        self.attendance_threshold_medium = 75
        self.marks_threshold_low = 50
        self.marks_threshold_medium = 70
        self.gpa_threshold_low = 2.0
        self.gpa_threshold_medium = 2.7
    
    def predict_risk(self, attendance_percentage, marks_percentage, gpa):
        """
        Predict student risk level based on attendance, marks, and GPA
        
        Args:
            attendance_percentage (float): Attendance percentage (0-100)
            marks_percentage (float): Average marks percentage (0-100)
            gpa (float): GPA (0-4.0 scale)
        
        Returns:
            dict: Risk assessment with level and advice
        """
        risk_score = 0
        
        # Attendance risk calculation
        if attendance_percentage < self.attendance_threshold_low:
            risk_score += 30
        elif attendance_percentage < self.attendance_threshold_medium:
            risk_score += 15
        
        # Marks risk calculation
        if marks_percentage < self.marks_threshold_low:
            risk_score += 40
        elif marks_percentage < self.marks_threshold_medium:
            risk_score += 20
        
        # GPA risk calculation
        if gpa < self.gpa_threshold_low:
            risk_score += 20
        elif gpa < self.gpa_threshold_medium:
            risk_score += 10
        
        # Determine risk level
        if risk_score >= 50:
            risk_level = "HIGH"
        elif risk_score >= 25:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        # Generate advice
        advice = self._generate_advice(
            attendance_percentage,
            marks_percentage,
            gpa,
            risk_level
        )
        
        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "advice": advice,
            "attendance_score": attendance_percentage,
            "marks_score": marks_percentage,
            "gpa_score": gpa
        }
    
    def _generate_advice(self, attendance, marks, gpa, risk_level):
        """
        Generate personalized advice based on performance metrics
        """
        advice_parts = []
        
        if attendance < self.attendance_threshold_low:
            advice_parts.append("Critical: Improve attendance immediately. Missing classes is severely impacting your learning.")
        elif attendance < self.attendance_threshold_medium:
            advice_parts.append("Focus on attending classes regularly. Consistent attendance is key to academic success.")
        
        if marks < self.marks_threshold_low:
            advice_parts.append("Your marks are below passing level. Consider seeking additional tutoring and study support.")
        elif marks < self.marks_threshold_medium:
            advice_parts.append("Work on improving your marks. Review course materials and practice regularly.")
        
        if gpa < self.gpa_threshold_low:
            advice_parts.append("Your GPA is critically low. Meet with academic advisors and create an improvement plan.")
        elif gpa < self.gpa_threshold_medium:
            advice_parts.append("Aim to improve your GPA by focusing on assignments and exam preparation.")
        
        if not advice_parts:
            if risk_level == "LOW":
                advice_parts.append("Excellent performance! Keep up the good work and maintain your current study habits.")
        
        return " ".join(advice_parts) if advice_parts else "Continue working hard and stay focused on your studies."
    
    def predict_from_data(self, data):
        """
        Predict risk from a dictionary of student data
        
        Args:
            data (dict): Dictionary containing attendance, marks, and gpa
        
        Returns:
            dict: Risk assessment
        """
        attendance = data.get('attendance', 0)
        marks = data.get('marks', 0)
        gpa = data.get('gpa', 0)
        
        return self.predict_risk(attendance, marks, gpa)


# ML-based predictor (Phase 2 - Optional)
class MLStudentRiskPredictor:
    """
    Machine Learning based predictor for student risk assessment
    Requires scikit-learn and training data
    """
    
    def __init__(self):
        self.model = None
        self.is_trained = False
    
    def train(self, X_train, y_train):
        """
        Train the ML model
        
        Args:
            X_train: Training features (attendance, marks, gpa)
            y_train: Training labels (risk levels)
        """
        try:
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.preprocessing import LabelEncoder
            
            # Encode labels
            self.label_encoder = LabelEncoder()
            y_encoded = self.label_encoder.fit_transform(y_train)
            
            # Train model
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
            self.model.fit(X_train, y_encoded)
            
            self.is_trained = True
            return True
        except ImportError:
            print("scikit-learn not installed. Install with: pip install scikit-learn")
            return False
        except Exception as e:
            print(f"Training error: {e}")
            return False
    
    def predict(self, attendance, marks, gpa):
        """
        Predict risk using trained ML model
        
        Args:
            attendance: Attendance percentage
            marks: Marks percentage
            gpa: GPA
        
        Returns:
            str: Predicted risk level
        """
        if not self.is_trained:
            raise Exception("Model is not trained. Call train() first.")
        
        # Make prediction
        features = [[attendance, marks, gpa]]
        prediction = self.model.predict(features)
        risk_level = self.label_encoder.inverse_transform(prediction)[0]
        
        return risk_level


# Example usage
if __name__ == "__main__":
    # Test rule-based predictor
    predictor = StudentRiskPredictor()
    
    # Test cases
    test_cases = [
        {"attendance": 90, "marks": 85, "gpa": 3.5},  # Good student
        {"attendance": 70, "marks": 65, "gpa": 2.8},  # Average student
        {"attendance": 45, "marks": 45, "gpa": 1.9},  # At-risk student
    ]
    
    for test in test_cases:
        result = predictor.predict_from_data(test)
        print(f"\nTest: {test}")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Advice: {result['advice']}")
