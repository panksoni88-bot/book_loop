from django import forms
from .models import Book, Review


class BookForm(forms.ModelForm):

    class Meta:
        model = Book

        fields = [
            'title',
            'author',
            'isbn',
            'category',
            'description',
            'condition',
            'price',
            'location',
            'book_image'
        ]

        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4
            }),
        }


class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ['rating', 'review']

        widgets = {
            'rating': forms.RadioSelect(attrs={'class': 'rating-select'}),
            'review': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Share your experience with this book...'
            }),
        }