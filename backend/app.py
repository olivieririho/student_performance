from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config.config import Config

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Ensure JWT configuration is set
app.config['JWT_SECRET_KEY'] = Config.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = Config.JWT_ACCESS_TOKEN_EXPIRES

# Enable CORS
CORS(app)

# Initialize JWT
jwt = JWTManager(app)

# Database configuration
engine = create_engine(app.config['MYSQL_CONNECTION_STRING'])
SessionLocal = sessionmaker(bind=engine)

# Import routes
from routes.auth import auth_bp
from routes.student import student_bp
from routes.teacher import teacher_bp
from routes.admin import admin_bp
from routes.ai import ai_bp

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(student_bp, url_prefix='/api/student')
app.register_blueprint(teacher_bp, url_prefix='/api/teacher')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(ai_bp, url_prefix='/api/ai')

# JWT error handlers
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token has expired', 'detail': 'Please login again to get a new token'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    print(f"JWT Invalid Token Error: {error}")
    return jsonify({'error': 'Invalid token', 'detail': str(error)}), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    print(f"JWT Unauthorized Error: {error}")
    return jsonify({'error': 'Authorization token is missing', 'detail': 'Please provide a valid Bearer token in the Authorization header'}), 401

@jwt.revoked_token_loader
def revoked_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token has been revoked', 'detail': 'Please login again'}), 401

# Debug endpoint to log request headers
@app.route('/api/debug-headers', methods=['GET', 'POST'])
def debug_headers():
    from flask import request
    auth_header = request.headers.get('Authorization', 'NOT FOUND')
    return jsonify({
        'authorization_header': auth_header[:100] + '...' if len(auth_header) > 100 else auth_header,
        'all_headers': dict(request.headers)
    })

# Check JWT configuration
@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    return jsonify({
        'jwt_secret_configured': bool(app.config.get('JWT_SECRET_KEY')),
        'jwt_secret_length': len(str(app.config.get('JWT_SECRET_KEY', ''))),
        'token_expires': str(app.config.get('JWT_ACCESS_TOKEN_EXPIRES'))
    })

# Root endpoint
@app.route('/')
def index():
    return jsonify({
        'message': 'Student Performance Management System API',
        'version': '1.0.0',
        'endpoints': {
            'auth': '/api/auth',
            'students': '/api/students',
            'teachers': '/api/teachers',
            'admin': '/api/admin',
            'ai': '/api/ai'
        }
    })

# Health check endpoint
@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

# Token test endpoint - verify if JWT is working
@app.route('/api/test-token', methods=['GET'])
@jwt_required()
def test_token():
    user_id = get_jwt_identity()
    return jsonify({
        'valid': True, 
        'user_id': user_id, 
        'message': 'Token is valid',
        'token_working': True
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
