from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tnc_final.db'
app.config['SECRET_KEY'] = 'une_cle_tres_secrete_senegal_2026'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- MODÈLES DE DONNÉES ---

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)

class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    telephone = db.Column(db.String(20), nullable=False)
    quartier = db.Column(db.String(100), nullable=False)
    bouquet = db.Column(db.String(50), nullable=False)
    date_inscription = db.Column(db.DateTime, default=datetime.utcnow)

# Initialisation de la base et création de l'admin par défaut
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='Thierno').first():
        admin_user = User(username='Thierno', password='TNC2026') # Changez le MDP ici
        db.session.add(admin_user)
        db.session.commit()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- ROUTES PUBLIQUES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/inscription', methods=['POST'])
def s_inscrire():
    nouveau = Client(
        nom=request.form['nom'],
        telephone=request.form['tel'],
        quartier=request.form['quartier'],
        bouquet=request.form['bouquet']
    )
    db.session.add(nouveau)
    db.session.commit()
    return "<h1>Demande envoyée ! TNC vous contactera.</h1><a href='/'>Retour</a>"

# --- ROUTES ADMIN SÉCURISÉES ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('admin'))
        flash('Identifiants incorrects')
    return render_template('login.html')

@app.route('/admin_panel')
@login_required
def admin():
    clients = Client.query.order_by(Client.date_inscription.desc()).all()
    return render_template('admin.html', clients=clients)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)