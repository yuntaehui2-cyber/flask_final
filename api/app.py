import os
from datetime import datetime
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import sqlite3
import pymysql

app = Flask(__name__)
CORS(app)

MYSQL_HOST = '127.0.0.1'      
MYSQL_USER = 'root'           
MYSQL_PASSWORD = '1234'       
MYSQL_PORT = 3306             
MYSQL_DB = 'todo_log_db'      

SQLITE_DB = 'todo.db'

def init_db():
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS member (
            idx INTEGER PRIMARY KEY AUTOINCREMENT,
            uname TEXT NOT NULL,
            uid TEXT UNIQUE NOT NULL,
            upwd TEXT NOT NULL,
            datetime TEXT NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS todolist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            uid TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            datetime TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def log_query_to_mysql(sql_statement):
    try:
        query_type = sql_statement.strip().split()[0].lower()
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn = pymysql.connect(host=MYSQL_HOST, user=MYSQL_USER, password=MYSQL_PASSWORD, port=MYSQL_PORT, database=MYSQL_DB)
        cursor = conn.cursor()
        query = "INSERT INTO query_log (type, sql_text, datetime) VALUES (%s, %s, %s)"
        cursor.execute(query, (query_type, sql_statement, current_time))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"MySQL 로그 실패: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json or {}
    uid = data.get('uid', '').strip()
    upwd = data.get('upwd', '').strip()
    
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    log_query_to_mysql(f"SELECT uid, uname FROM member WHERE uid = '{uid}' AND upwd = '{upwd}'")
    cursor.execute("SELECT uid, uname FROM member WHERE uid = ? AND upwd = ?", (uid, upwd))
    user = cursor.fetchone()
    
    if not user:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_query_to_mysql(f"INSERT INTO member (uname, uid, upwd, datetime) VALUES ('테스터', '{uid}', '{upwd}', '{now}')")
        try:
            cursor.execute("INSERT INTO member (uname, uid, upwd, datetime) VALUES (?, ?, ?, ?)", ('테스터', uid, upwd, now))
            conn.commit()
        except:
            pass
        user = (uid, '테스터')
    conn.close()
    return jsonify({'success': True, 'uid': user[0], 'uname': user[1]})

@app.route('/todos', methods=['GET'])
def get_todos():
    uid = request.args.get('uid', 'test')
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    log_query_to_mysql(f"SELECT id, title, uid, completed, datetime FROM todolist WHERE uid = '{uid}'")
    cursor.execute("SELECT id, title, uid, completed, datetime FROM todolist WHERE uid = ?", (uid,))
    rows = cursor.fetchall()
    conn.close()
    todos = [{'id': r[0], 'title': r[1], 'uid': r[2], 'completed': bool(r[3]), 'datetime': r[4]} for r in rows]
    return jsonify(todos)

@app.route('/todos', methods=['POST'])
def add_todo():
    data = request.json or {}
    title = data.get('title')
    uid = data.get('uid', 'test')
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if not title: return jsonify({'error': '내용 없음'}), 400
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    log_query_to_mysql(f"INSERT INTO todolist (title, uid, completed, datetime) VALUES ('{title}', '{uid}', 0, '{now}')")
    cursor.execute("INSERT INTO todolist (title, uid, completed, datetime) VALUES (?, ?, 0, ?)", (title, uid, now))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': new_id, 'title': title, 'uid': uid, 'completed': False, 'datetime': now}), 201

@app.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.json or {}
    completed = 1 if data.get('completed') else 0
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    log_query_to_mysql(f"UPDATE todolist SET completed = {completed} WHERE id = {todo_id}")
    cursor.execute("UPDATE todolist SET completed = ? WHERE id = ?", (completed, todo_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'id': todo_id})

@app.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    conn = sqlite3.connect(SQLITE_DB)
    cursor = conn.cursor()
    log_query_to_mysql(f"DELETE FROM todolist WHERE id = {todo_id}")
    cursor.execute("DELETE FROM todolist WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'id': todo_id})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
