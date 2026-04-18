from library import app, db
from flask import render_template, redirect, request, url_for, flash, session
from library.models import *
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import exc
from datetime import date

def isAdmin(self): 
    if self.userType == 'admin':
        return True
    else:
        return False

                                            #home page

@app.route('/')
def home_page():
    return render_template('./login/home.html')




                                            #login/register pages



@app.route('/register', methods=['GET', 'POST'])
def register_page():
    session.pop('_flashes', None)
    if request.method=='POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        try:
            if username == 'admin' and password == 'admin':
                add_user = User(username=username, email_address=email, password_hash=password, userType = 'admin')  
                db.session.add(add_user)
                db.session.commit()
                return render_template('./login/user_login.html')     
            add_user = User(username=username, email_address=email, password_hash=password)       
            db.session.add(add_user)
            db.session.commit()
            return render_template('./login/user_login.html')
        except exc.SQLAlchemyError:
            db.session.rollback()
            flash('User already exists', category='danger')
    return render_template('./login/register.html')

@app.route('/login', methods=['GET', 'POST'])
def user_login_page():
    session.pop('_flashes', None)
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        this_user = User.query.filter_by(username = username).first()
        
        if this_user and not isAdmin(this_user):
            if password == this_user.password_hash :
                login_user(this_user)
                return redirect(url_for('books_page'))
        else:
            flash('Wrong credentials', category='danger')
    return render_template('./login/user_login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login_page():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        admin = User.query.filter_by(username = username).first()
        if username == 'admin' and password == 'admin' and isAdmin(admin):
            login_user(admin)
            return redirect(url_for('admin_dashboard'))
    return render_template('./login/admin_login.html')



                                            #User pages



@app.route('/books', methods=['GET', 'POST'])
@login_required
def books_page():
    if isAdmin(current_user):
        return 404
    user_request_books = Userbook.query.filter_by(u_id=current_user.u_id)
    list_books = Book.query.all()
    x=[]
    books_avl=[]
    for i in user_request_books:
        x.append(Book.query.filter_by(b_id=i.b_id).first())
    for i in list_books:
        if i in x:
            continue
        else:
            books_avl.append(i)

    if request.method == 'POST':
        filter = request.form.get('search')
        z=[]
        for i in books_avl:
            if i.title == filter or i.author == filter or i.section_books.name == filter:
                z.append(i)
        books_avl = z
    return render_template('./user_page/books.html', books_avl=books_avl)

@app.route('/mybooks', methods=['GET', 'POST'])
@login_required
def mybooks_page():
    if isAdmin(current_user):
        return 404
    granted_books_list=[]

    list_books = Grantedbook.query.all()
    for x in list_books:
        if x.u_username == current_user.username:
            y = x.issue_date
            issue_date = int(str(y[:4]) + str(y[5:7]) + str(y[8:10]))
            if str(y[5:7]) == str(date.today().month):
                c_date = int(str(date.today().year) + str(date.today().month) + str(date.today().day))
            else:

                m = int(date.today().month)-1
                if int(date.today().month) in (1,3,5,7,8,10,12):
                    d = int(date.today().day)+31
                elif int(date.today().month) in (4,6,9,11):
                    d = int(date.today().day)+30
                else:
                    d = int(date.today().day)+28
                c_date = int(str(date.today().year) + str(m) + str(d))

            if  c_date - issue_date > 5:
                book_to_be_revoked = Grantedbook.query.filter_by(g_id = x.g_id).first()
                db.session.delete(book_to_be_revoked)
                db.session.commit()
                return redirect(url_for('mybooks_page'))
            e=Book.query.filter_by(title=x.b_title).first()
            granted_books_list.append((e.title, e.author, current_user.username, x.issue_date))
            # current_user.granted_books.append(x)
    completed_books = Completedbook.query.all()
    completed_books_list = []
    for x in completed_books:
        if x.u_username == current_user.username:
            book=Book.query.filter_by(title=x.b_title).first()
            completed_books_list.append((book.title, book.author, current_user.username, x.issue_date, x.return_date, x.c_id))
    if request.method == 'POST':
        filter = request.form.get('search')
        l=[]
        k=[]
        for i in granted_books_list:
            if filter == i[0] or filter == i[1]:
                l.append(i)
        for j in completed_books_list:
            if filter == j[0] or filter == j[1]:
                k.append(j)
        granted_books_list = l
        completed_books_list = k   
    db.session.commit()
    return render_template('./user_page/mybooks.html', granted_books_list=granted_books_list, completed_books_list=completed_books_list)

@app.route('/return_book/<string:t>/<string:u>')
@login_required
def return_book(t,u):
    if isAdmin(current_user):
        return 404
    elem = Grantedbook.query.filter_by(b_title=t, u_username=u).first()
    db.session.delete(elem)
    db.session.commit()
    return redirect(url_for('mybooks_page'))

@app.route('/completed_book/<string:t>/<string:u>')
@login_required
def completed_book(t,u):
    if isAdmin(current_user):
        return 404
    elem = Grantedbook.query.filter_by(b_title=t, u_username=u).first()
    z=Completedbook(b_title=t, u_username=u, issue_date=elem.issue_date, return_date=date.today())
    for i in current_user.completed_books:
        if t in i.b_title:
            db.session.delete(elem)
            db.session.commit()
            return redirect(url_for('mybooks_page'))      
    current_user.completed_books.append(z)
    db.session.add(z)
    db.session.delete(elem)
    db.session.commit()               
    return redirect(url_for('mybooks_page'))


@app.route('/request_book/<int:id>')
@login_required
def request_book(id):
    if isAdmin(current_user):
        return 404
    elem = Book.query.filter_by(b_id=id).first()
    current_user.books.append(elem)
    db.session.commit()   
    return redirect(url_for('books_page'))

@app.route('/user_stats')
@login_required
def user_stats():
    if isAdmin(current_user):
        return 404
    l = Section.query.all()
    k = Grantedbook.query.all()
    books_list1=[['books', 'issue date']]
    for i in k:
        if i.u_username == current_user.username:
            books_list1.append([str(i.b_title), int(str(i.issue_date[:4]) + str(i.issue_date[5:7]) + str(i.issue_date[8:10]))])
   
    section_list=[['Section name', 'No of books']]
    for i in l:
        section_list.append([str(i.name), int(len(i.books))])
    return render_template('./user_page/user_stats.html', section_list=section_list, books_list1=books_list1)

@app.route('/user_filter')
@login_required
def user_filter():
    if isAdmin(current_user):
        return 404
    return redirect(url_for(''))



                                            #Admin pages



@app.route('/admin_dashboard', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    if not isAdmin(current_user):
        return 404
    list_sections = Section.query.all()
    list_books = Book.query.all()
    if request.method == 'POST':
        l=[]
        filter = request.form.get('search')
        for i in list_sections:
            if i.name == filter:
                l.append(i)
        list_sections = l

    return render_template('./admin_page/admin_dashboard.html', list_sections=list_sections, list_books = list_books)

@app.route('/add_section', methods=['GET', 'POST'])
@login_required
def add_section():
    if not isAdmin(current_user):
        return 404
    if request.method == 'POST':
        name = request.form.get('name')
        date = request.form.get('date')
        image = request.files['image']
        description = request.form.get('description')
        try:
            section = Section(name=name, date=date, image=image.read(), description=description)
            current_user.sections.append(section)
            db.session.add(section)
            db.session.commit()
        except exc.SQLAlchemyError:
            db.session.rollback()
            flash('Section already exists', category='danger')
            return render_template('./admin_page/add_section.html')
        return redirect(url_for('admin_dashboard'))
    return render_template('./admin_page/add_section.html')


@app.route('/update_section/<int:id>', methods=['GET', 'POST'])
@login_required
def update_section(id):
    if not isAdmin(current_user):
        return 404
    if request.method == 'POST':
        name = request.form.get('name')
        date = request.form.get('date')
        description = request.form.get('description')
        x = Section.query.filter_by(s_id = id).first()
        x.name = name
        x.date = date
        x.description =description        
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    current_section = Section.query.filter_by(s_id = id).first()
    return render_template('./admin_page/update_section.html', current_section=current_section)


@app.route('/delete_section/<int:id>')
@login_required
def del_section(id):
    if not isAdmin(current_user):
        return 404
    s=Section.query.get(id)
    for i in s.books:
        db.session.delete(i)
    db.session.delete(s)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/delete_book/<int:id>')
@login_required
def del_book(id):
    if not isAdmin(current_user):
        return 404
    b=Book.query.get(id)
    db.session.delete(b)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/add_book/<int:id>', methods=['GET', 'POST'])
@login_required
def add_book(id):
    if not isAdmin(current_user):
        return 404
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        content = request.files['content']
        image = request.files['image']
        this_section = Section.query.get(id)
        try:
            book = Book(title=title, author=author, content=content.read(), image=image.read(), section_cat=this_section.s_id)
            db.session.add(book)
            db.session.commit()
        except exc.SQLAlchemyError:
            db.session.rollback()
            flash('Book already exists', category='danger')
            return render_template('./admin_page/add_book.html', this_section=this_section)
        return redirect(url_for('admin_dashboard'))
    this_section = Section.query.get(id)
    return render_template('./admin_page/add_book.html', this_section=this_section)

@app.route('/admin_requests', methods=['GET', 'POST'])
@login_required
def admin_requests():
    if not isAdmin(current_user):
        return 404
    user_list=User.query.all()
    list_of_requests=[]
    for user in user_list:
        if user.u_id == 1:
            continue
        else:
            for book in user.books:
                list_of_requests.append((book.title, user.u_id, user.username, user.granted_books, user.completed_books, book.b_id))
    granted_list = Grantedbook.query.all()
    if request.method == 'POST':
        filter = request.form.get('search')
        l=[]
        k=[]
        for i in list_of_requests:
            if filter == i[0] or filter == i[2]:
                l.append(i)
        for j in granted_list:
            if filter == j.b_title or filter == j.u_username:
                k.append(j)
        granted_list = k
        list_of_requests = l


    return render_template('./admin_page/admin_requests.html',list_of_requests=list_of_requests, granted_list=granted_list)

@app.route('/admin_reject/<string:t>/<int:id>')
@login_required
def admin_reject(t,id):
    if not isAdmin(current_user):
        return 404
    q=Book.query.filter_by(title=t).first()
    w=q.b_id
    x=Userbook.query.filter_by(u_id=id, b_id=w).first()
    db.session.delete(x)
    db.session.commit()
    return redirect(url_for('admin_requests'))

@app.route('/admin_grant/<string:t>/<int:id>')
@login_required
def admin_grant(t,id):
    if not isAdmin(current_user):
        return 404
    book=Book.query.filter_by(title=t).first()
    book_id=book.b_id
    user=User.query.filter_by(u_id=id).first()
    username=user.username
    x=Userbook.query.filter_by(u_id=id, b_id=book_id).first()
    db.session.delete(x)
    if len(user.granted_books) == 5 :
        flash('User can have maximum of 5 books', category='danger')
        db.session.commit()
        return redirect(url_for('admin_requests'))
    for i in user.granted_books:
        if t == i.b_title:
            flash('Book already issued', category='danger')
            db.session.commit()
            return redirect(url_for('admin_requests'))
    y=Grantedbook(b_title=t, u_username=username, issue_date=date.today() )
    db.session.add(y)
    user.granted_books.append(y)
    db.session.commit()
    return redirect(url_for('admin_requests'))

@app.route('/admin_revoke/<string:b>/<string:u>')
@login_required
def admin_revoke(b,u):
    if not isAdmin(current_user):
        return 404
    x=Grantedbook.query.filter_by(b_title=b, u_username=u).first()
    db.session.delete(x)
    db.session.commit()
    return redirect(url_for('admin_requests'))


@app.route('/admin_stats')
@login_required
def admin_stats():
    if not isAdmin(current_user):
        return 404
    l = Section.query.all()
    m = Completedbook.query.all()
    k = Grantedbook.query.all()
    
    section_list=[['Section name', 'No of books']]

    books_list1=[]
    books_list2=[]

    for i in l:
        section_list.append([str(i.name), int(len(i.books))])
    for i in m:
        books_list1.append([str(i.b_title), int(len(i.user_completed_books))])
    for i in k:
        books_list2.append([str(i.b_title), int(len(i.user_granted_books))])
    
    for com in books_list1:
        for gra in books_list2:
            if com[0] == gra[0]:
                com[1] += gra[1]
                books_list2.remove(gra)
                
    books_list = [['Book name', 'No of books']]
    books_list.extend(books_list1)
    books_list.extend(books_list2)

    return render_template('./admin_page/admin_stats.html', section_list=section_list, books_list=books_list)



                                            #logout



@app.route('/logout')
@login_required
def logout_page():
    logout_user()
    return redirect(url_for('home_page'))