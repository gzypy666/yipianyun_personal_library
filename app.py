from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

# 读取图书数据
def load_books():
    if not os.path.exists("books.json"):
        with open("books.json", "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=4)
    with open("books.json", "r", encoding="utf-8") as f:
        return json.load(f)

# 保存图书数据
def save_books(books):
    with open("books.json", "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=4)

# 读取借阅记录
def load_borrows():
    if not os.path.exists("borrow.json"):
        with open("borrow.json", "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=4)
    with open("borrow.json", "r", encoding="utf-8") as f:
        return json.load(f)

# 保存借阅记录
def save_borrows(borrows):
    with open("borrow.json", "w", encoding="utf-8") as f:
        json.dump(borrows, f, ensure_ascii=False, indent=4)

# 首页
@app.route('/')
def index():
    books = load_books()
    borrows = load_borrows()
    return render_template('index.html', books=books, borrows=borrows)

# 添加图书
@app.route("/add", methods=["POST"])
def add_book():
    books = load_books()  # 加载图书数据
    title = request.form['title']
    author = request.form['author']
    publisher = request.form['publisher']
    pubdate = request.form['pubdate']
    intro = request.form['intro']

    new_book = {
        "id": len(books) + 1,
        "title": title,
        "author": author,
        "publisher": publisher,
        "pubdate": pubdate,
        "intro": intro,
        "status": "在馆"
    }
    books.append(new_book)
    save_books(books)  # 注意：这里要把 books 传进去！
    return redirect("/")

# 借书
@app.route('/borrow', methods=['POST'])
def borrow_book():
    book_id = int(request.form['book_id'])
    user_name = request.form['user']
    borrow_date = request.form['borrow_date']
    return_date = request.form['return_date']

    books = load_books()
    for b in books:
        if b['id'] == book_id:
            b['status'] = "已借出"
    save_books(books)

    borrows = load_borrows()
    new_borrow = {
        "borrow_id": len(borrows) + 1,
        "book_id": book_id,
        "user_name": user_name,
        "borrow_date": borrow_date,
        "return_date": return_date,
        "real_return": "",
        "status": "借阅中"
    }
    borrows.append(new_borrow)
    save_borrows(borrows)
    return redirect(url_for('index'))

# 还书
@app.route('/giveback/<int:borrow_id>')
def give_back(borrow_id):
    borrows = load_borrows()
    book_id = None
    for b in borrows:
        if b['borrow_id'] == borrow_id:
            b['status'] = "已归还"
            b['real_return'] = datetime.today().strftime("%Y-%m-%d")
            book_id = b['book_id']
            break
    save_borrows(borrows)

    books = load_books()
    for b in books:
        if b['id'] == book_id:
            b['status'] = "在馆"
    save_books(books)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)