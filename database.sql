-- Очищення (якщо запускаєш не вперше)
DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;

-- 1. Таблиця книг
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(150) NOT NULL,
    status VARCHAR(20) DEFAULT 'В наявності' -- Може бути 'В наявності' або 'Видана'
);

-- 2. Таблиця видачі (Журнал)
CREATE TABLE loans (
    id SERIAL PRIMARY KEY,
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    reader_name VARCHAR(150) NOT NULL,
    loan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. ТРИГЕР 1: Коли книгу видають, змінюємо її статус на "Видана"
CREATE OR REPLACE FUNCTION set_book_borrowed()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE books SET status = 'Видана' WHERE id = NEW.book_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER after_loan_insert
AFTER INSERT ON loans
FOR EACH ROW
EXECUTE PROCEDURE set_book_borrowed();

-- 4. ТРИГЕР 2: Коли книгу повертають (видаляємо запис з журналу), статус стає "В наявності"
CREATE OR REPLACE FUNCTION set_book_available()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE books SET status = 'В наявності' WHERE id = OLD.book_id;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER after_loan_delete
AFTER DELETE ON loans
FOR EACH ROW
EXECUTE PROCEDURE set_book_available();