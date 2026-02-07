# ViewSets provide full CRUD operations automatically

from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Author, Book, Member, Loan
from .serializers import (
    AuthorSerializer,
    BookSerializer,
    MemberSerializer,
    LoanSerializer
)


class AuthorViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Authors
    
    Provides:
    - GET /api/authors/ - List all authors
    - POST /api/authors/ - Create new author
    - GET /api/authors/{id}/ - Get specific author
    - PUT /api/authors/{id}/ - Update author
    - DELETE /api/authors/{id}/ - Delete author
    """
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'nationality']
    ordering_fields = ['name', 'author_id']


class BookViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Books
    
    Provides full CRUD operations + custom actions
    """
    queryset = Book.objects.select_related('author').all()
    serializer_class = BookSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['available', 'author', 'publication_year']
    search_fields = ['title', 'isbn', 'author__name']
    ordering_fields = ['title', 'publication_year', 'book_id']
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get all available books"""
        books = self.queryset.filter(available=True)
        serializer = self.get_serializer(books, many=True)
        return Response(serializer.data)


class MemberViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Members
    
    Provides full CRUD operations
    """
    queryset = Member.objects.all()
    serializer_class = MemberSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'email', 'contact_number']
    ordering_fields = ['name', 'join_date', 'member_id']
    
    @action(detail=True, methods=['get'])
    def loan_history(self, request, pk=None):
        """Get loan history for a specific member"""
        member = self.get_object()
        loans = member.loans.all()
        serializer = LoanSerializer(loans, many=True)
        return Response(serializer.data)


class LoanViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Loans
    
    Provides full CRUD operations + custom actions
    """
    queryset = Loan.objects.select_related('member', 'book').all()
    serializer_class = LoanSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['member', 'book']
    search_fields = ['member__name', 'book__title']
    ordering_fields = ['loan_date', 'return_date', 'loan_id']
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get all active loans (not yet returned)"""
        loans = self.queryset.filter(return_date__isnull=True)
        serializer = self.get_serializer(loans, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get overdue loans (customize the logic as needed)"""
        from django.utils import timezone
        from datetime import timedelta
        
        # Books not returned after 14 days
        overdue_date = timezone.now().date() - timedelta(days=14)
        loans = self.queryset.filter(
            return_date__isnull=True,
            loan_date__lt=overdue_date
        )
        serializer = self.get_serializer(loans, many=True)
        return Response(serializer.data)