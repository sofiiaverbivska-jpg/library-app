import os
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, redirect, url_for, flash
import psycopg2
import psycopg2.extras

app = Flask(__name__)
app.secret_key = 'library_secret_key'

# --- Налаштування БД ---
DB_HOST = "localhost"
DB_NAME = "library_db"
DB_USER = "postgres"
DB_PASS = os.environ.get("DB_PASS")

def get_db():
    conn = psycopg2.connect(
        host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS, client_encoding='UTF8'
    )
    conn.cursor_factory = psycopg2.extras.RealDictCursor
    return conn

# --- Головна сторінка (Каталог книг) ---
@app.route('/')
def index():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM books ORDER BY id DESC")
    books = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', books=books)

# --- Додавання книги ---
@app.route('/book/new', methods=['GET', 'POST'])
def create_book():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO books (title, author) VALUES (%s, %s)", (title, author))
        conn.commit()
        cur.close()
        conn.close()
        flash('Книгу додано до каталогу!', 'success')
        return redirect(url_for('index'))
    return render_template('book_form.html', action="Додати")

# --- Редагування книги ---
@app.route('/book/<int:id>/edit', methods=['GET', 'POST'])
def edit_book(id):
    conn = get_db()
    cur = conn.cursor()
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        cur.execute("UPDATE books SET title = %s, author = %s WHERE id = %s", (title, author, id))
        conn.commit()
        cur.close()
        conn.close()
        flash('Дані книги оновлено!', 'success')
        return redirect(url_for('index'))
    
    cur.execute("SELECT * FROM books WHERE id = %s", (id,))
    book = cur.fetchone()
    cur.close()
    conn.close()
    return render_template('book_form.html', book=book, action="Редагувати")

# --- Видалення книги ---
@app.route('/book/<int:id>/delete', methods=['POST'])
def delete_book(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM books WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    flash('Книгу видалено з каталогу!', 'success')
    return redirect(url_for('index'))

# --- Сторінка видачі книги (Викликає тригер) ---
@app.route('/book/<int:id>/borrow', methods=['GET', 'POST'])
def borrow_book(id):
    conn = get_db()
    cur = conn.cursor()
    if request.method == 'POST':
        reader_name = request.form['reader_name']
        # Додаємо запис у журнал. Тригер автоматично змінить статус книги на "Видана"
        cur.execute("INSERT INTO loans (book_id, reader_name) VALUES (%s, %s)", (id, reader_name))
        conn.commit()
        cur.close()
        conn.close()
        flash('Книгу успішно видано читачу!', 'success')
        return redirect(url_for('index'))
    
    cur.execute("SELECT * FROM books WHERE id = %s", (id,))
    book = cur.fetchone()
    cur.close()
    conn.close()
    return render_template('borrow_form.html', book=book)

# --- Журнал видачі (Активні читачі) ---
@app.route('/loans')
def view_loans():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT loans.id, loans.reader_name, loans.loan_date, books.title 
        FROM loans 
        JOIN books ON loans.book_id = books.id 
        ORDER BY loans.id DESC
    """)
    loans = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('loans.html', loans=loans)

# --- Повернення книги (Викликає тригер) ---
@app.route('/loan/<int:id>/return', methods=['POST'])
def return_book(id):
    conn = get_db()
    cur = conn.cursor()
    # Видаляємо запис з журналу. Тригер автоматично змінить статус книги на "В наявності"
    cur.execute("DELETE FROM loans WHERE id = %s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    flash('Книгу повернуто до бібліотеки!', 'success')
    return redirect(url_for('view_loans'))

if __name__ == '__main__':
    app.run(debug=True, port=8080)