from django.db import models
from django.core.validators import EmailValidator


class Author(models.Model):
    """Author entity - writes many books"""
    author_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=100)
    biography = models.TextField(blank=True, null=True)
    nationality = models.CharField(max_length=50, blank=True, null=True)
    
    class Meta:
        db_table = 'author'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Book(models.Model):
    """Book entity - written by one author, can be borrowed many times"""
    book_id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True)
    publication_year = models.IntegerField()
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='books',
        db_column='author_id'
    )
    available = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'book'
        ordering = ['title']
    
    def __str__(self):
        return f"{self.title} by {self.author.name}"


class Member(models.Model):
    """Member entity - can borrow many books"""
    member_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.CharField(
        max_length=100,
        unique=True,
        validators=[EmailValidator()]
    )
    contact_number = models.CharField(max_length=20)
    join_date = models.DateField(auto_now_add=True)
    address = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        db_table = 'member'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.email})"


class Loan(models.Model):
    """Loan entity - links member and book with borrowing details"""
    loan_id = models.BigAutoField(primary_key=True)
    member = models.ForeignKey(
        Member,
        on_delete=models.CASCADE,
        related_name='loans',
        db_column='member_id'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='loans',
        db_column='book_id'
    )
    loan_date = models.DateField(auto_now_add=True)
    return_date = models.DateField(null=True, blank=True)
    
    class Meta:
        db_table = 'loan'
        ordering = ['-loan_date']
    
    def __str__(self):
        return f"{self.member.name} borrowed {self.book.title}"
    
    def save(self, *args, **kwargs):
        """Update book availability when loan is created/updated"""
        if not self.pk:  # New loan
            self.book.available = False
            self.book.save()
        elif self.return_date:  # Book returned
            self.book.available = True
            self.book.save()
        super().save(*args, **kwargs)