from .errors import AppError, specific_error_handler, unexpected_error_handler
from flask import Flask
from backend.accounts.routes import accounts_bp
from frontend.routes import frontend_bp



app = Flask(__name__)

app.register_error_handler(AppError, specific_error_handler)
app.register_error_handler(Exception, unexpected_error_handler)

app.register_blueprint(frontend_bp)
app.register_blueprint(accounts_bp)


if __name__ == "__main__":
    app.run(debug=True, port=5000)