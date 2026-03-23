from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # auth
    path('registro/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='library/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # libros
    path('', views.book_list, name='book_list'),
    path('libro/<int:pk>/', views.book_detail, name='book_detail'),
    path('libro/nuevo/', views.book_create, name='book_create'),
    path('libro/<int:pk>/editar/', views.book_edit, name='book_edit'),
    path('libro/<int:pk>/eliminar/', views.book_delete, name='book_delete'),

    # autores
    path('autores/', views.author_list, name='author_list'),
    path('autor/<int:pk>/', views.author_detail, name='author_detail'),
    path('autor/nuevo/', views.author_create, name='author_create'),

    # prestamos
    path('libro/<int:pk>/prestar/', views.loan_book, name='loan_book'),
    path('prestamo/<int:pk>/devolver/', views.return_book, name='return_book'),
    path('mis-prestamos/', views.my_loans, name='my_loans'),

    # reseñas
    path('libro/<int:pk>/resena/', views.add_review, name='add_review'),
    path('resena/<int:pk>/eliminar/', views.delete_review, name='delete_review'),
]
