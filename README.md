# Biblioteca Digital

Proyecto Django para gestión de préstamos y devoluciones de libros.

## Funcionalidades

- Catálogo de libros con portadas
- Gestión de autores
- Sistema de préstamos y devoluciones
- Historial de préstamos por usuario
- Valoraciones y reseñas de libros
- Buscador avanzado (por título, autor, ISBN, género)
- Registro y autenticación de usuarios
- Panel de administración

## Instalación

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Uso

1. Crear un superusuario para acceder al panel de admin
2. Desde /admin/ añadir autores y libros
3. Los usuarios pueden registrarse, buscar libros, pedir préstamos y dejar reseñas
