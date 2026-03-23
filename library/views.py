from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta

from .models import Book, Author, Loan, Review
from .forms import RegisterForm, BookForm, AuthorForm, ReviewForm, SearchForm


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Cuenta creada correctamente.')
            return redirect('book_list')
    else:
        form = RegisterForm()
    return render(request, 'library/register.html', {'form': form})


def book_list(request):
    books = Book.objects.all()
    form = SearchForm(request.GET)

    if form.is_valid():
        query = form.cleaned_data.get('query')
        genre = form.cleaned_data.get('genre')
        available_only = form.cleaned_data.get('available_only')

        if query:
            books = books.filter(
                Q(title__icontains=query) |
                Q(authors__name__icontains=query) |
                Q(isbn__icontains=query) |
                Q(genre__icontains=query)
            ).distinct()

        if genre:
            books = books.filter(genre__icontains=genre)

        if available_only:
            books = [b for b in books if b.is_available]

    genres = Book.objects.values_list('genre', flat=True).distinct().order_by('genre')
    genres = [g for g in genres if g]

    return render(request, 'library/book_list.html', {
        'books': books,
        'form': form,
        'genres': genres,
    })


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    reviews = book.reviews.all()
    user_review = None
    review_form = None

    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()
        if not user_review:
            review_form = ReviewForm()

    return render(request, 'library/book_detail.html', {
        'book': book,
        'reviews': reviews,
        'user_review': user_review,
        'review_form': review_form,
    })


@login_required
def book_create(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para crear libros.')
        return redirect('book_list')

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Libro creado correctamente.')
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form, 'title': 'Añadir libro'})


@login_required
def book_edit(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para editar libros.')
        return redirect('book_list')

    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Libro actualizado.')
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'library/book_form.html', {'form': form, 'title': 'Editar libro'})


@login_required
def book_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos para eliminar libros.')
        return redirect('book_list')

    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        book.delete()
        messages.success(request, 'Libro eliminado.')
        return redirect('book_list')
    return render(request, 'library/book_confirm_delete.html', {'book': book})


def author_list(request):
    authors = Author.objects.all()
    return render(request, 'library/author_list.html', {'authors': authors})


def author_detail(request, pk):
    author = get_object_or_404(Author, pk=pk)
    books = author.books.all()
    return render(request, 'library/author_detail.html', {'author': author, 'books': books})


@login_required
def author_create(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos.')
        return redirect('author_list')

    if request.method == 'POST':
        form = AuthorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Autor creado.')
            return redirect('author_list')
    else:
        form = AuthorForm()
    return render(request, 'library/author_form.html', {'form': form, 'title': 'Añadir autor'})


@login_required
def loan_book(request, pk):
    book = get_object_or_404(Book, pk=pk)

    if not book.is_available:
        messages.error(request, 'No hay copias disponibles.')
        return redirect('book_detail', pk=pk)

    active_loan = Loan.objects.filter(book=book, user=request.user, returned_date__isnull=True).first()
    if active_loan:
        messages.warning(request, 'Ya tienes este libro en préstamo.')
        return redirect('book_detail', pk=pk)

    if request.method == 'POST':
        due_date = timezone.now().date() + timedelta(days=14)
        Loan.objects.create(book=book, user=request.user, due_date=due_date)
        messages.success(request, f'Préstamo realizado. Fecha de devolución: {due_date}')
        return redirect('my_loans')

    return render(request, 'library/loan_confirm.html', {'book': book})


@login_required
def return_book(request, pk):
    loan = get_object_or_404(Loan, pk=pk, user=request.user, returned_date__isnull=True)

    if request.method == 'POST':
        loan.returned_date = timezone.now().date()
        loan.save()
        messages.success(request, f'"{loan.book.title}" devuelto correctamente.')
        return redirect('my_loans')

    return render(request, 'library/return_confirm.html', {'loan': loan})


@login_required
def my_loans(request):
    active_loans = Loan.objects.filter(user=request.user, returned_date__isnull=True)
    past_loans = Loan.objects.filter(user=request.user, returned_date__isnull=False)
    return render(request, 'library/my_loans.html', {
        'active_loans': active_loans,
        'past_loans': past_loans,
    })


@login_required
def add_review(request, pk):
    book = get_object_or_404(Book, pk=pk)

    if Review.objects.filter(book=book, user=request.user).exists():
        messages.warning(request, 'Ya has dejado una reseña para este libro.')
        return redirect('book_detail', pk=pk)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.book = book
            review.user = request.user
            review.save()
            messages.success(request, 'Reseña añadida.')
            return redirect('book_detail', pk=pk)
    else:
        form = ReviewForm()

    return render(request, 'library/add_review.html', {'form': form, 'book': book})


@login_required
def delete_review(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    book_pk = review.book.pk
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Reseña eliminada.')
    return redirect('book_detail', pk=book_pk)
