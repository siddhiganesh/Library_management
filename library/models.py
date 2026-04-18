from library import db, login_manager
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)


class User(db.Model, UserMixin):
    def get_id(self):
        return (self.u_id)
    u_id = db.Column(db.Integer(), primary_key=True)
    username = db.Column(db.String(30), nullable=False, unique=True)
    email_address = db.Column(db.String(50), nullable=False, unique=True)
    password_hash = db.Column(db.String(60), nullable=False)
    userType = db.Column(db.String(20), default = 'user')
    sections = db.relationship('Section', backref='admin_sections', secondary= 'usersection')
    books = db.relationship('Book', backref='user_request_books', secondary='userbook') 
    granted_books = db.relationship('Grantedbook', backref='user_granted_books', secondary='usergranted')
    completed_books = db.relationship('Completedbook', backref='user_completed_books', secondary='usercompleted')

class Section(db.Model):
    s_id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(20), nullable=False, unique=True)
    date = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(), nullable=True)
    description = db.Column(db.String(200), nullable=False)
    books = db.relationship('Book', backref='section_books')

class Book(db.Model):
    b_id = db.Column(db.Integer(), primary_key=True)
    title = db.Column(db.String(30), nullable=False, unique=True)
    author = db.Column(db.String(30), nullable=False)
    content = db.Column(db.LargeBinary, nullable=False)
    image = db.Column(db.String(), nullable=True)
    section_cat = db.Column(db.Integer(), db.ForeignKey('section.s_id'))

class Grantedbook(db.Model):
    g_id = db.Column(db.Integer(), primary_key=True)
    b_title = db.Column(db.String(30), nullable=False)
    u_username = db.Column(db.String(30), nullable=False)
    issue_date = db.Column(db.Text, nullable=False)

class Completedbook(db.Model):
    c_id = db.Column(db.Integer(), primary_key=True)
    b_title = db.Column(db.String(30), nullable=False)
    u_username = db.Column(db.String(30), nullable=False)
    issue_date = db.Column(db.Text, nullable=False)
    return_date = db.Column(db.Text, nullable=False)


#one to many tables
#section -> book


#many to many tables
#user(admin) -> section
#user -> book
#user -> grantedbook 
#user -> completedbook

class Usercompleted(db.Model):
    u_id = db.Column('User', db.ForeignKey('user.u_id'), primary_key=True)
    c_id = db.Column('Completedbook', db.ForeignKey('completedbook.c_id'), primary_key=True)

class Usergranted(db.Model):
    u_id = db.Column('User', db.ForeignKey('user.u_id'), primary_key=True)
    g_id = db.Column('Grantedbook', db.ForeignKey('grantedbook.g_id'), primary_key=True)

class Userbook(db.Model):
    u_id = db.Column('User', db.ForeignKey('user.u_id'), primary_key=True)
    b_id = db.Column('Book', db.ForeignKey('book.b_id'), primary_key=True)

class Usersection(db.Model):
    u_id = db.Column('User', db.ForeignKey('user.u_id'), primary_key=True)
    b_id = db.Column('Section', db.ForeignKey('section.s_id'), primary_key=True)