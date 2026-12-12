from django import forms
from .models import ExchangeRequest
from books.models import Book


class ExchangeRequestForm(forms.ModelForm):

    offered_book = forms.ModelChoiceField(
        queryset=Book.objects.none(),
        label="Select Your Book"
    )

    class Meta:
        model = ExchangeRequest
        fields = ['offered_book', 'message']

        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Write a message to the seller...'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user:
            self.fields['offered_book'].queryset = Book.objects.filter(
                seller=user,
                is_available=True
            )