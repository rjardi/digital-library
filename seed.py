import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biblioteca.settings')
django.setup()

from django.contrib.auth.models import User
from library.models import Author, Book, Loan, Review
from datetime import date, timedelta
from django.utils import timezone

# Limpiar datos previos
Review.objects.all().delete()
Loan.objects.all().delete()
Book.objects.all().delete()
Author.objects.all().delete()
User.objects.filter(is_superuser=False).delete()

# Crear usuarios
users = []
user_data = [
    ('maria', 'maria@ejemplo.com'),
    ('carlos', 'carlos@ejemplo.com'),
    ('lucia', 'lucia@ejemplo.com'),
    ('pedro', 'pedro@ejemplo.com'),
    ('ana', 'ana@ejemplo.com'),
]
for username, email in user_data:
    u = User.objects.create_user(username=username, email=email, password='test1234')
    users.append(u)
    print(f'  Usuario: {username}')

# Crear superusuario si no existe
if not User.objects.filter(is_superuser=True).exists():
    admin = User.objects.create_superuser('admin', 'admin@ejemplo.com', 'admin1234')
    print(f'  Superusuario: admin / admin1234')

# Crear autores
authors_data = [
    ('Gabriel García Márquez', 'Escritor colombiano, premio Nobel de Literatura en 1982.', date(1927, 3, 6)),
    ('Isabel Allende', 'Escritora chilena, una de las más leídas en lengua española.', date(1942, 8, 2)),
    ('Jorge Luis Borges', 'Escritor argentino, maestro del cuento corto y la literatura fantástica.', date(1899, 8, 24)),
    ('Miguel de Cervantes', 'Escritor español, autor de Don Quijote de la Mancha.', date(1547, 9, 29)),
    ('Pablo Neruda', 'Poeta chileno, premio Nobel de Literatura en 1971.', date(1904, 7, 12)),
    ('Julio Cortázar', 'Escritor argentino, maestro del relato corto y la novela experimental.', date(1914, 8, 26)),
    ('Mario Vargas Llosa', 'Escritor peruano, premio Nobel de Literatura en 2010.', date(1936, 3, 28)),
    ('Federico García Lorca', 'Poeta y dramaturgo español de la Generación del 27.', date(1898, 6, 5)),
]
authors = []
for name, bio, birth in authors_data:
    a = Author.objects.create(name=name, bio=bio, birth_date=birth)
    authors.append(a)
    print(f'  Autor: {name}')

# Crear libros
books_data = [
    ('Cien años de soledad', '9780307474728', 'La historia de la familia Buendía en el pueblo ficticio de Macondo.', 'Novela', 471, 3, [0], date(1967, 5, 30)),
    ('El amor en los tiempos del cólera', '9780307389732', 'Una historia de amor que dura más de cincuenta años.', 'Novela', 368, 2, [0], date(1985, 1, 1)),
    ('La casa de los espíritus', '9780553383805', 'Saga familiar que abarca cuatro generaciones en Chile.', 'Novela', 433, 2, [1], date(1982, 1, 1)),
    ('Ficciones', '9780802130303', 'Colección de cuentos que exploran laberintos, espejos y paradojas.', 'Cuento', 174, 2, [2], date(1944, 1, 1)),
    ('El Aleph', '9780142437889', 'Colección de relatos fantásticos y filosóficos.', 'Cuento', 146, 1, [2], date(1949, 1, 1)),
    ('Don Quijote de la Mancha', '9780060934347', 'Las aventuras del ingenioso hidalgo y su escudero Sancho Panza.', 'Novela', 863, 4, [3], date(1605, 1, 16)),
    ('Veinte poemas de amor y una canción desesperada', '9780142437704', 'Poemario que explora el amor y la naturaleza.', 'Poesía', 80, 2, [4], date(1924, 1, 1)),
    ('Rayuela', '9788437604572', 'Novela que se puede leer en múltiples órdenes.', 'Novela', 600, 2, [5], date(1963, 1, 1)),
    ('La ciudad y los perros', '9788420471839', 'Primera novela de Vargas Llosa ambientada en un colegio militar.', 'Novela', 344, 1, [6], date(1963, 1, 1)),
    ('La fiesta del Chivo', '9788466318754', 'Novela sobre la dictadura de Trujillo en República Dominicana.', 'Novela', 518, 2, [6], date(2000, 1, 1)),
    ('Romancero gitano', '9788420671819', 'Poemario que mezcla lo popular andaluz con lo culto.', 'Poesía', 96, 2, [7], date(1928, 1, 1)),
    ('Crónica de una muerte anunciada', '9780307350428', 'Reconstrucción de un asesinato anunciado en un pueblo.', 'Novela', 120, 3, [0], date(1981, 1, 1)),
]
books = []
for title, isbn, desc, genre, pages, stock, author_idxs, pub_date in books_data:
    b = Book.objects.create(
        title=title, isbn=isbn, description=desc,
        genre=genre, pages=pages, stock=stock, published_date=pub_date
    )
    for idx in author_idxs:
        b.authors.add(authors[idx])
    books.append(b)
    print(f'  Libro: {title}')

# Crear préstamos (algunos activos, algunos devueltos)
today = timezone.now().date()
loans_data = [
    # (user_idx, book_idx, days_ago_loan, devuelto)
    (0, 0, 20, True),
    (0, 3, 10, False),
    (1, 1, 15, True),
    (1, 5, 5, False),
    (2, 2, 25, True),
    (2, 7, 3, False),
    (3, 4, 30, True),
    (3, 8, 7, False),
    (4, 6, 12, True),
    (4, 11, 2, False),
    (0, 9, 18, True),
    (1, 10, 8, False),
]
for user_idx, book_idx, days_ago, returned in loans_data:
    loan_date = today - timedelta(days=days_ago)
    due = loan_date + timedelta(days=14)
    loan = Loan.objects.create(
        book=books[book_idx],
        user=users[user_idx],
        due_date=due,
        returned_date=loan_date + timedelta(days=days_ago - 2) if returned else None,
    )
    status = 'devuelto' if returned else 'activo'
    print(f'  Préstamo: {users[user_idx].username} -> {books[book_idx].title} ({status})')

# Crear reseñas
reviews_data = [
    (0, 0, 5, 'Una obra maestra absoluta. Macondo se queda contigo para siempre.'),
    (1, 0, 4, 'Increíble pero a veces algo denso. Lo recomiendo.'),
    (2, 0, 5, 'El mejor libro que he leído en mi vida.'),
    (0, 5, 5, 'El clásico de los clásicos. Imprescindible.'),
    (1, 5, 4, 'Largo pero vale cada página.'),
    (3, 5, 3, 'Me costó un poco al principio pero luego engancha.'),
    (2, 2, 4, 'Una saga familiar muy potente. Gran narrativa.'),
    (4, 3, 5, 'Borges es un genio. Cada cuento es un universo.'),
    (3, 7, 4, 'Cortázar rompe todas las reglas y funciona.'),
    (0, 1, 4, 'Preciosa historia de amor. García Márquez en su mejor momento.'),
    (4, 11, 5, 'Corto pero intensísimo. Se lee de una sentada.'),
    (1, 9, 4, 'Novela muy dura pero necesaria. Vargas Llosa genial.'),
]
for user_idx, book_idx, rating, comment in reviews_data:
    Review.objects.create(
        book=books[book_idx],
        user=users[user_idx],
        rating=rating,
        comment=comment,
    )
    print(f'  Reseña: {users[user_idx].username} -> {books[book_idx].title} ({rating}/5)')

print('\nSeed completado!')
print(f'  {User.objects.count()} usuarios')
print(f'  {Author.objects.count()} autores')
print(f'  {Book.objects.count()} libros')
print(f'  {Loan.objects.count()} préstamos')
print(f'  {Review.objects.count()} reseñas')
print('\nUsuarios de prueba (password: test1234): maria, carlos, lucia, pedro, ana')
print('Admin: admin / admin1234')
