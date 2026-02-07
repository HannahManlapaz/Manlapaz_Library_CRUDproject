from django.contrib import admin
from .models import Author, Book, Member, Loan


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['author_id', 'name', 'nationality', 'books_count']
    search_fields = ['name', 'nationality']
    list_filter = ['nationality']
    
    def books_count(self, obj):
        return obj.books.count()
    books_count.short_description = 'Number of Books'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['book_id', 'title', 'author', 'isbn', 'publication_year', 'available']
    search_fields = ['title', 'isbn', 'author__name']
    list_filter = ['available', 'publication_year', 'author']
    list_editable = ['available']
    autocomplete_fields = ['author']


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ['member_id', 'name', 'email', 'contact_number', 'join_date', 'active_loans']
    search_fields = ['name', 'email', 'contact_number']
    list_filter = ['join_date']
    readonly_fields = ['join_date']
    
    def active_loans(self, obj):
        return obj.loans.filter(return_date__isnull=True).count()
    active_loans.short_description = 'Active Loans'


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ['loan_id', 'member', 'book', 'loan_date', 'return_date', 'is_active']
    search_fields = ['member__name', 'book__title']
    list_filter = ['loan_date', 'return_date']
    autocomplete_fields = ['member', 'book']
    readonly_fields = ['loan_date']
    
    def is_active(self, obj):
        return obj.return_date is None
    is_active.boolean = True
    is_active.short_description = 'Currently Borrowed'