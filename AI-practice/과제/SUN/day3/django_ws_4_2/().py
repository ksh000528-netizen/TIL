# coding: utf-8
Book.objects.create(title='도서1',author='작가1',pubdate = '2025-01-01',price = 10000, adult = True)
Book.objects.create(title='도서2',author='작가2',pubdate = '2025-01-01',price = 10000, adult = True)
Book.objects.create(title='도서3',author='작가3',pubdate = '2025-01-01',price = 10000, adult = True)

for book in Book.objects.all():
    print(book.title)
