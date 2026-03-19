from django.contrib import admin
from .models import Author, Book, Loan, Review


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'birth_date')
    search_fields = ('name',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'isbn', 'genre', 'stock', 'created_at')
    list_filter = ('genre',)
    search_fields = ('title', 'isbn')
    filter_horizontal = ('authors',)


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'loan_date', 'due_date', 'returned_date')
    list_filter = ('returned_date',)
    search_fields = ('book__title', 'user__username')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'rating', 'created_at')
    list_filter = ('rating',)
