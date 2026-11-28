import os
import sys

# Ensure backend directory is in Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
backend_dir = os.path.join(parent_dir, 'backend')

if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from app import create_app

# WSGI application callable for Vercel Serverless
app = create_app()

@app.route('/api', methods=['GET'])
@app.route('/api/', methods=['GET'])
def api_root():
    return {
        "status": "online",
        "service": "Waymark REST API",
        "docs": "/api/health"
    }, 200

if __name__ == '__main__':
    app.run()
