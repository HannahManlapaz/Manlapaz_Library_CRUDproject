# Converts models to JSON and vice versa

from rest_framework import serializers
from .models import Author, Book, Member, Loan


class AuthorSerializer(serializers.ModelSerializer):
    """Serializer for Author with book count"""
    books_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Author
        fields = ['author_id', 'name', 'biography', 'nationality', 'books_count']
        read_only_fields = ['author_id']
    
    def get_books_count(self, obj):
        return obj.books.count()


class BookSerializer(serializers.ModelSerializer):
    """Serializer for Book with author details"""
    author_name = serializers.CharField(source='author.name', read_only=True)
    
    class Meta:
        model = Book
        fields = [
            'book_id', 'title', 'isbn', 'publication_year',
            'author', 'author_name', 'available'
        ]
        read_only_fields = ['book_id', 'available']


class MemberSerializer(serializers.ModelSerializer):
    """Serializer for Member with active loans count"""
    active_loans = serializers.SerializerMethodField()
    
    class Meta:
        model = Member
        fields = [
            'member_id', 'name', 'email', 'contact_number',
            'join_date', 'address', 'active_loans'
        ]
        read_only_fields = ['member_id', 'join_date']
    
    def get_active_loans(self, obj):
        return obj.loans.filter(return_date__isnull=True).count()


class LoanSerializer(serializers.ModelSerializer):
    """Serializer for Loan with member and book details"""
    member_name = serializers.CharField(source='member.name', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)
    is_returned = serializers.SerializerMethodField()
    
    class Meta:
        model = Loan
        fields = [
            'loan_id', 'member', 'member_name', 'book', 'book_title',
            'loan_date', 'return_date', 'is_returned'
        ]
        read_only_fields = ['loan_id', 'loan_date']
    
    def get_is_returned(self, obj):
        return obj.return_date is not None
    
    def validate(self, data):
        """Validate that book is available for loan"""
        if not data['book'].available and not self.instance:
            raise serializers.ValidationError(
                "This book is currently not available for loan."
            )
        return data