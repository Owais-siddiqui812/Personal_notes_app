from flask import Flask, render_template, request, session, redirect
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os 
app= Flask(__name__,template_folder='templates')

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'notes.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'mysecretkey'
db = SQLAlchemy(app)
class User(db.Model):
    __tablename__='users'
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(100),unique=True,nullable=False)
    password=db.Column(db.String(100),nullable=False)

class Note(db.Model):
    __tablename__='notes'
    id=db.Column(db.Integer,primary_key=True)
    title=db.Column(db.String(200),nullable=False)
    content=db.Column(db.Text,nullable=False)
    created_at=db.Column(db.DateTime,default=datetime.utcnow)
    user_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=False)
    
with app.app_context():
    db.create_all()
    
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username=request.form.get('username')
        password=request.form.get('password')
        if User.query.filter_by(username=username).first():
            return 'Username already exists'
        new_user=User(username=username,password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user=User.query.filter_by(username=username).first()
        if user and user.password == password:
            session['user_id'] = user.id
            return redirect('/')
        else:
            return 'Invalid username or password'
    return render_template('login.html')
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/login')


@app.route('/', methods=['GET', 'POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    user_id = session['user_id']
    if request.method=='POST':
        title = request.form.get('title')
        content = request.form.get('content')
        new_note= Note(title=title, content=content, user_id=user_id)
        db.session.add(new_note)
        db.session.commit()
        return redirect('/')
    notes=Note.query.filter_by(user_id=user_id).all()
    return render_template('dashboard.html', notes=notes)

@app.route('/edit/<int:note_id>', methods=['GET', 'POST'])
def edit_note(note_id):
    if 'user_id' not in session:
        return redirect('/login')
    user_id = session['user_id']
    note= Note.query.get_or_404(note_id)
    if note.user_id != user_id:
        return 'Unauthorized', 403
    if request.method == 'POST':
        title= request.form.get('title')
        content = request.form.get('content')
        note.title = title
        note.content = content
        db.session.commit()
        return redirect('/')
    return render_template('edit.html', note=note) 
@app.route('/delete/<int:note_id>')
def delete_note(note_id):
    if 'user_id' not in session:
        return redirect('/login')
    user_id=session['user_id']
    note = Note.query.get_or_404(note_id)
    if note.user_id != user_id:
        return 'Unauthorized', 403
    db.session.delete(note)
    db.session.commit()
    return redirect('/')





if __name__ == '__main__':
    app.run(debug=True)