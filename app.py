from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DATABASE = 'habits.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def create_db():
    if not os.path.exists(DATABASE):
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER,
                completion_date TEXT NOT NULL,
                FOREIGN KEY (habit_id) REFERENCES habits (id)
            )
        ''')
        conn.commit()
        conn.close()

from datetime import date, timedelta

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/habits', methods=['GET'])
def get_habits():
    conn = get_db_connection()
    habits = conn.execute('SELECT * FROM habits ORDER BY id').fetchall()
    completions = conn.execute('SELECT * FROM completions').fetchall()
    conn.close()

    habit_list = []
    for habit in habits:
        habit_dict = dict(habit)
        habit_dict['completions'] = [c['completion_date'] for c in completions if c['habit_id'] == habit['id']]
        habit_list.append(habit_dict)

    # Generate dates for the last 30 days
    today = date.today()
    dates_data = []
    for i in range(30):
        d = today - timedelta(days=i)
        dates_data.append({
            'date': d.strftime('%Y-%m-%d'),
            'day': d.strftime('%a')  # Short day name, e.g., 'Mon'
        })
    dates_data.reverse()

    return jsonify({'habits': habit_list, 'dates': dates_data})

@app.route('/add_habit', methods=['POST'])
def add_habit():
    data = request.get_json()
    name = data.get('name')
    if name:
        conn = get_db_connection()
        conn.execute('INSERT INTO habits (name) VALUES (?)', (name,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Habit name is required'}), 400

@app.route('/complete_habit', methods=['POST'])
def complete_habit():
    data = request.get_json()
    habit_id = data.get('habit_id')
    completion_date = data.get('date')

    if not habit_id or not completion_date:
        return jsonify({'success': False, 'error': 'Habit ID and date are required'}), 400

    conn = get_db_connection()
    existing_completion = conn.execute(
        'SELECT id FROM completions WHERE habit_id = ? AND completion_date = ?',
        (habit_id, completion_date)
    ).fetchone()

    if existing_completion:
        conn.execute('DELETE FROM completions WHERE id = ?', (existing_completion['id'],))
    else:
        conn.execute('INSERT INTO completions (habit_id, completion_date) VALUES (?, ?)',
                     (habit_id, completion_date))

    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/delete_habit/<int:habit_id>', methods=['DELETE'])
def delete_habit(habit_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM completions WHERE habit_id = ?', (habit_id,))
    conn.execute('DELETE FROM habits WHERE id = ?', (habit_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    create_db()
    app.run(debug=True, port=5000)
