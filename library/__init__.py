from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SECRET_KEY'] = '0f87bbea996827c609cac276'
db = SQLAlchemy(app)
app.app_context().push()
login_manager = LoginManager(app)

from library.models import *
from library import routes