"""Account provisioning and administrator-only pages."""
import secrets

import click
from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db, query

accounts = Blueprint('accounts', __name__, url_prefix='/admin/users', cli_group=None)


def new_password_hash(password, confirmation, is_admin):
    minimum = 12 if is_admin else 6
    if len(password) < minimum or not password.strip() or password != confirmation:
        raise ValueError(f'密码至少 {minimum} 位，不能全为空格，两次输入需要一致。')
    return generate_password_hash(password)


def create_user(name, password, confirmation, *, is_admin=False):
    name = name.strip()
    if not name:
        raise ValueError('请填写用户名。')
    password_hash = new_password_hash(password, confirmation, is_admin)
    with get_db() as conn:
        result = conn.execute('INSERT INTO users (username,password_hash,is_admin) VALUES (?,?,?) '
                              'ON CONFLICT(username) DO NOTHING', (name, password_hash, is_admin))
        if not result.rowcount:
            raise ValueError('这个用户名已被使用。')


@accounts.cli.command('create-admin')
@click.argument('username')
def create_admin(username):
    """Create a new administrator in the configured database."""
    password = click.prompt('管理员密码（至少 12 位）', hide_input=True, confirmation_prompt='确认密码')
    try:
        create_user(username, password, password, is_admin=True)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f'已创建管理员 {username.strip()}。')


@accounts.before_request
def require_admin():
    if not g.user['is_admin']:
        abort(403)
    if request.method == 'POST':
        token = session.get('admin_csrf')
        if not token or not secrets.compare_digest(token.encode(), request.form.get('csrf', '').encode()):
            abort(400)
        # Serialize changes and recheck the actor in case another admin just revoked access.
        get_db().execute('BEGIN IMMEDIATE')
        if not query('SELECT 1 FROM users WHERE id=? AND is_admin=1 AND is_active=1 AND session_version=?',
                     (g.user['id'], g.user['session_version']), one=True):
            abort(403)
    elif 'admin_csrf' not in session:
        session['admin_csrf'] = secrets.token_urlsafe(32)


@accounts.get('')
def users():
    search = request.args.get('search', '').strip()
    scopes = {'all': '1', 'admins': 'is_admin=1', 'disabled': 'is_active=0'}
    scope = request.args.get('scope', 'all')
    if scope not in scopes:
        abort(400)
    where = ' WHERE instr(lower(username), lower(?)) > 0'
    counts = query('SELECT COUNT(*) AS "all", SUM(is_admin) AS admins, SUM(1-is_active) AS disabled '
                   'FROM users' + where, (search,), one=True)
    total = counts[scope] or 0
    pages = max(1, (total + 19) // 20)
    page = min(max(1, request.args.get('page', 1, type=int)), pages)
    rows = query('SELECT id,username,is_admin,is_active,datetime(created_at,"localtime") AS created '
                 'FROM users' + where + ' AND ' + scopes[scope] + ' ORDER BY id DESC LIMIT 20 OFFSET ?',
                 (search, (page - 1) * 20))
    return render_template('users.html', users=rows, counts=counts, total=total, page=page, pages=pages,
                           filters=dict(search=search, scope=scope))


def update_user(user):
    action = request.form.get('action')
    own = user['id'] == g.user['id']
    if action == 'password':
        if own:
            row = query('SELECT password_hash FROM users WHERE id=?', (user['id'],), one=True)
            if not check_password_hash(row['password_hash'], request.form.get('current_password', '')):
                raise ValueError('当前密码不正确。')
        value = new_password_hash(request.form.get('password', ''), request.form.get('confirm_password'),
                                  user['is_admin'])
        field, message = 'password_hash', '密码已更新。'
    else:
        changes = {
            'promote': ('is_admin', 1, '已设为管理员。'),
            'demote': ('is_admin', 0, '已设为普通用户。'),
            'disable': ('is_active', 0, '账号已停用，学习记录已保留。'),
            'enable': ('is_active', 1, '账号已启用。'),
        }
        if own or action not in changes:
            abort(400)
        field, value, message = changes[action]
    with get_db() as conn:
        conn.execute(f'UPDATE users SET {field}=?, session_version=session_version+1 WHERE id=?',
                     (value, user['id']))
    if own:
        session.clear()
        flash('密码已修改，请用新密码登录。', 'success')
        return redirect(url_for('login', next='accounts'))
    flash(message, 'success')
    return redirect(url_for('accounts.edit_user', uid=user['id']))


@accounts.route('/new', methods=['GET', 'POST'])
@accounts.route('/<int:uid>', methods=['GET', 'POST'])
def edit_user(uid=None):
    user = None
    if uid is not None:
        user = query('SELECT id,username,is_admin,is_active FROM users WHERE id=?', (uid,), one=True)
        if not user:
            abort(404)
    error = None
    if request.method == 'POST':
        try:
            if user:
                return update_user(user)
            role = request.form.get('role', 'user')
            if role not in ('user', 'admin'):
                abort(400)
            create_user(request.form.get('username', ''), request.form.get('password', ''),
                        request.form.get('confirm_password'), is_admin=role == 'admin')
            flash('账号已创建。', 'success')
            return redirect(url_for('accounts.users'))
        except ValueError as exc:
            error = str(exc)
    return render_template('user_form.html', user=user, error=error), 400 if error else 200
