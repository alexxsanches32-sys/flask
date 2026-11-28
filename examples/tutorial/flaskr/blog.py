from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for
)
from werkzeug.exceptions import abort
from .auth import login_required, salvar_arquivo
from .models import db, Post

bp = Blueprint('blog', __name__)

@bp.route('/')
def index():
    posts = Post.query.order_by(Post.created.desc()).all()
    return render_template('blog/index.html', posts=posts)

@bp.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        imagem = request.files.get('imagem_post')
        error = None

        if not title:
            error = 'O título é obrigatório.'

        if error is not None:
            flash(error)
        else:
            nome_imagem = salvar_arquivo(imagem)
            post = Post(
                title=title,
                body=body,
                author_id=g.user.id,
                imagem_post=nome_imagem
            )
            db.session.add(post)
            db.session.commit()
            return redirect(url_for('blog.index'))

    return render_template('blog/create.html')

def get_post(id, check_author=True):
    post = db.session.get(Post, id)
    if post is None:
        abort(404, f"Post id {id} não existe.")
    if check_author and post.author_id != g.user.id:
        abort(403)
    return post

@bp.route('/<int:id>/update', methods=('GET', 'POST'))
@login_required
def update(id):
    post = get_post(id)

    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        imagem = request.files.get('imagem_post')
        error = None

        if not title:
            error = 'O título é obrigatório.'

        if error is not None:
            flash(error)
        else:
            post.title = title
            post.body = body
            nome_imagem = salvar_arquivo(imagem)
            if nome_imagem:
                post.imagem_post = nome_imagem
            db.session.commit()
            return redirect(url_for('blog.index'))

    return render_template('blog/update.html', post=post)

@bp.route('/<int:id>/delete', methods=('POST',))
@login_required
def delete(id):
    post = get_post(id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('blog.index'))
