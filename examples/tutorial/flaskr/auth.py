import os
import uuid
import functools
from flask import (
    Blueprint, flash, g, redirect, render_template, request, session, url_for, current_app
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from .models import db, User

bp = Blueprint('auth', __name__, url_prefix='/auth')

def salvar_arquivo(arquivo):
    if arquivo and arquivo.filename != '':
        nome_seguro = secure_filename(arquivo.filename)
        nome_unico = f"{uuid.uuid4().hex}_{nome_seguro}"
        caminho = os.path.join(current_app.config['UPLOAD_FOLDER'], nome_unico)
        arquivo.save(caminho)
        return nome_unico
    return None

@bp.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        avatar_file = request.files.get('avatar')
        error = None

        if not username:
            error = 'Usuário é obrigatório.'
        elif not password:
            error = 'Senha é obrigatória.'
        elif User.query.filter_by(username=username).first() is not None:
            error = f"Usuário {username} já está cadastrado."

        if error is None:
            nome_avatar = salvar_arquivo(avatar_file)
            novo_usuario = User(
                username=username,
                password=generate_password_hash(password),
                avatar=nome_avatar
            )
            db.session.add(novo_usuario)
            db.session.commit()
            return redirect(url_for('auth.login'))

        flash(error)

    return render_template('auth/register.html')

@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        error = None
        user = User.query.filter_by(username=username).first()

        if user is None:
            error = 'Usuário incorreto.'
        elif not check_password_hash(user.password, password):
            error = 'Senha incorreta.'

        if error is None:
            session.clear()
            session['user_id'] = user.id
            return redirect(url_for('index'))

        flash(error)

    return render_template('auth/login.html')

@bp.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = db.session.get(User, user_id)

@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view
