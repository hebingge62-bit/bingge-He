"""App entry point."""
import os
from recipe import create_app


os.environ['FLASK_ENV'] = 'production'
os.environ['FLASK_DEBUG'] = '0'

app = create_app()

if __name__ == "__main__":
    app.run(host='localhost', port=5000, debug=False)