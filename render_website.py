import json
import os
import math
# from http.server import HTTPServer, SimpleHTTPRequestHandler
from livereload import Server
from jinja2 import Environment, FileSystemLoader, select_autoescape
from more_itertools import chunked

env = Environment(
    loader=FileSystemLoader('.'),
    autoescape=select_autoescape(['html', 'xml'])
)


def normalize_path(path):
    return path.replace('\\', '/')


def on_reload():

    with open("books/meta_data.json", "r") as my_file:
        meta_data_json = my_file.read()

    books = json.loads(meta_data_json)
    for book in books:
        book['img_src'] = normalize_path(book['img_src'])
        book['book_path'] = normalize_path(book['book_path'])
        book['alt'] = f"{book.get('title', 'Книга')} — {book.get('author', '')}"
        book['img_url'] = f"../books/{book['img_src']}"
        book['book_url'] = f"../books/{book['book_path']}"

    template = env.get_template('template.html')
    save_dir = "pages"
    os.makedirs(save_dir, exist_ok=True)

    books_per_page = 10
    books_chunks = list(chunked(books, books_per_page))
    total_pages = math.ceil(len(books) / books_per_page)
    for current_page_number, books_chunk in enumerate(books_chunks, 1):
        book_rows = list(chunked(books_chunk, 2))
        file_name = f'index{current_page_number}.html'
        file_path = os.path.join(save_dir, file_name)
        rendered_page = template.render(
            book_rows=book_rows,
            total_pages=total_pages,
            current_page_number=current_page_number
        )
        with open(file_path, 'w', encoding="utf8") as file:
            file.write(rendered_page)


on_reload()

server = Server()

server.watch('template.html', on_reload)

server.serve(root='.')


# server = HTTPServer(('0.0.0.0', 8000), SimpleHTTPRequestHandler)
# server.serve_forever()
