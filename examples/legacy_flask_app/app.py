"""Legacy Flask application — no docstrings, minimal type hints, typical technical debt."""

import os
import json
import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, g

app = Flask(__name__)
DATABASE = os.environ.get('DB_PATH', 'app.db')


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')
    db.execute('''CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        status TEXT DEFAULT 'pending',
        user_id INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    db.commit()


@app.route('/api/users', methods=['GET'])
def get_users():
    db = get_db()
    users = db.execute('SELECT * FROM users').fetchall()
    return jsonify([dict(u) for u in users])


@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data or 'username' not in data or 'email' not in data:
        return jsonify({'error': 'username and email required'}), 400
    db = get_db()
    try:
        db.execute('INSERT INTO users (username, email) VALUES (?, ?)',
                   (data['username'], data['email']))
        db.commit()
        return jsonify({'message': 'User created'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Username already exists'}), 409


@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    if user is None:
        return jsonify({'error': 'User not found'}), 404
    return jsonify(dict(user))


@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    db = get_db()
    status = request.args.get('status')
    if status:
        tasks = db.execute('SELECT * FROM tasks WHERE status = ?', (status,)).fetchall()
    else:
        tasks = db.execute('SELECT * FROM tasks').fetchall()
    return jsonify([dict(t) for t in tasks])


@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({'error': 'title is required'}), 400
    db = get_db()
    db.execute('INSERT INTO tasks (title, description, user_id) VALUES (?, ?, ?)',
               (data['title'], data.get('description'), data.get('user_id')))
    db.commit()
    return jsonify({'message': 'Task created'}), 201


@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    db = get_db()
    task = db.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    if task is None:
        return jsonify({'error': 'Task not found'}), 404
    title = data.get('title', task['title'])
    description = data.get('description', task['description'])
    status = data.get('status', task['status'])
    db.execute('UPDATE tasks SET title=?, description=?, status=? WHERE id=?',
               (title, description, status, task_id))
    db.commit()
    return jsonify({'message': 'Task updated'})


@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    db = get_db()
    result = db.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    db.commit()
    if result.rowcount == 0:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify({'message': 'Task deleted'})


@app.route('/api/stats', methods=['GET'])
def get_stats():
    db = get_db()
    total_users = db.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    total_tasks = db.execute('SELECT COUNT(*) FROM tasks').fetchone()[0]
    pending = db.execute("SELECT COUNT(*) FROM tasks WHERE status='pending'").fetchone()[0]
    done = db.execute("SELECT COUNT(*) FROM tasks WHERE status='done'").fetchone()[0]
    return jsonify({
        'total_users': total_users,
        'total_tasks': total_tasks,
        'pending_tasks': pending,
        'completed_tasks': done,
    })


if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True, port=5000)
