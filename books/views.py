from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count
from orders.models import Order
from .models import Book, Review, Wishlist
from .forms import BookForm, ReviewForm

# NEW: ML Smart Search import
from .ml.book_similarity import smart_search, recommend_books


# Statuses that mean the buyer actually received the book
RECEIVED_STATUSES = ['Delivered', 'Completed']


def user_can_review(user, book):
    """Buyer must have purchased AND received the book."""
    return Order.objects.filter(
        buyer=user,
        book=book,
        status__in=RECEIVED_STATUSES
    ).exists()


def _parse_price(value):
    """Safely parse a price filter; invalid/negative input -> None."""
    try:
        price = float(value)
        return price if price >= 0 else None
    except (TypeError, ValueError):
        return None


# Show all available books with search + advanced filters
def book_list(request):
    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip()
    author = request.GET.get('author', '').strip()
    condition = request.GET.get('condition', '').strip()
    sort = request.GET.get('sort', '')
    min_price_raw = request.GET.get('min_price', '').strip()
    max_price_raw = request.GET.get('max_price', '').strip()

    min_price = _parse_price(min_price_raw)
    max_price = _parse_price(max_price_raw)

    books = Book.objects.filter(is_available=True)

    # Keyword search across title, author and category
    if search:
        books = books.filter(
            Q(title__icontains=search) |
            Q(author__icontains=search) |
            Q(category__icontains=search)
        )

    # Dropdown filters
    if category:
        books = books.filter(category__iexact=category)
    if author:
        books = books.filter(author__iexact=author)
    if condition:
        books = books.filter(condition=condition)

    # Price range
    if min_price is not None:
        books = books.filter(price__gte=min_price)
    if max_price is not None:
        books = books.filter(price__lte=max_price)

    # Sorting
    if sort == 'price_low':
        books = books.order_by('price', 'title')
    elif sort == 'price_high':
        books = books.order_by('-price', 'title')
    else:
        books = books.order_by('-created_at')

    # Filter dropdown options (only values that actually exist)
    available = Book.objects.filter(is_available=True)
    categories = available.values_list(
        'category', flat=True
    ).distinct().order_by('category')
    authors = available.values_list(
        'author', flat=True
    ).distinct().order_by('author')

    # Human-readable summary of applied filters
    applied = []
    if search:
        applied.append(f'Search: "{search}"')
    if category:
        applied.append(f'Category: {category}')
    if author:
        applied.append(f'Author: {author}')
    if condition:
        applied.append(f'Condition: {condition}')
    if min_price is not None:
        applied.append(f'Min ₹{min_price:g}')
    if max_price is not None:
        applied.append(f'Max ₹{max_price:g}')
    if sort == 'price_low':
        applied.append('Price: Low to High')
    elif sort == 'price_high':
        applied.append('Price: High to Low')

    wishlisted_ids = set()
    if request.user.is_authenticated:
        wishlisted_ids = set(
            Wishlist.objects.filter(user=request.user)
            .values_list('book_id', flat=True)
        )

    return render(request, 'books/book_list.html', {
        'books': books,
        'search': search,
        'category': category,
        'author': author,
        'condition': condition,
        'sort': sort,
        'min_price': min_price_raw,
        'max_price': max_price_raw,
        'categories': categories,
        'authors': authors,
        'conditions': Book.CONDITION_CHOICES,
        'result_count': books.count(),
        'applied_filters': applied,
        'wishlisted_ids': wishlisted_ids,
    })


# Show details of one book (with ratings & reviews)
# Show details of one book (with ratings, reviews and related books)
def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    reviews = book.reviews.select_related('user').order_by('-created_at')
    stats = book.reviews.aggregate(
        avg=Avg('rating'),
        total=Count('id')
    )

    avg_rating = stats['avg'] or 0
    user_review = None
    can_review = False

    if request.user.is_authenticated:
        user_review = book.reviews.filter(user=request.user).first()
        can_review = (
            request.user != book.seller
            and user_review is None
            and user_can_review(request.user, book)
        )

    # ML Related Books
    other_books = list(
        Book.objects.filter(is_available=True).exclude(id=book.id)
    )

    related_books = []

    if other_books:
        books_for_similarity = [book] + other_books

        try:
            related_books = recommend_books(
                0, books_for_similarity, top_n=4
            )
        except ValueError:
            related_books = []

    # Fallback if ML gives no recommendations
    if not related_books:
        related_books = list(
            Book.objects.filter(
                is_available=True,
                category=book.category
            ).exclude(id=book.id)[:4]
        )

    # Final fallback if same category has no books
    if not related_books:
        related_books = list(
            Book.objects.filter(
                is_available=True
            ).exclude(id=book.id)[:4]
        )

    return render(request, 'books/book_detail.html', {
        'book': book,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'review_count': stats['total'],
        'avg_stars': '★' * round(avg_rating) + '☆' * (5 - round(avg_rating)),
        'user_review': user_review,
        'can_review': can_review,
        'in_wishlist': bool(
            request.user.is_authenticated
            and Wishlist.objects.filter(
                user=request.user, book=book
            ).exists()
        ),
        'related_books': related_books,
    })
# Write a review (only verified buyers who received the book)
@login_required
def add_review(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if book.seller == request.user:
        messages.error(request, "You cannot review your own book.")
        return redirect('book_detail', book_id=book.id)

    existing = book.reviews.filter(user=request.user).first()
    if existing:
        return redirect('edit_review', review_id=existing.id)

    if not user_can_review(request.user, book):
        messages.error(
            request,
            "Only buyers who have received this book can review it."
        )
        return redirect('book_detail', book_id=book.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.book = book
            review.user = request.user
            review.save()
            messages.success(request, "Thanks for your review!")
            return redirect('book_detail', book_id=book.id)
    else:
        form = ReviewForm()

    return render(request, 'books/review_form.html', {
        'form': form,
        'book': book,
        'editing': False,
    })


# Edit your own review
@login_required
def edit_review(request, review_id):
    review = get_object_or_404(Review, id=review_id)

    if review.user != request.user:
        messages.error(request, "You can only edit your own reviews.")
        return redirect('book_detail', book_id=review.book.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, "Review updated.")
            return redirect('book_detail', book_id=review.book.id)
    else:
        form = ReviewForm(instance=review)

    return render(request, 'books/review_form.html', {
        'form': form,
        'book': review.book,
        'editing': True,
    })


# Delete your own review (POST only)
@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id)

    if review.user != request.user:
        messages.error(request, "You can only delete your own reviews.")
        return redirect('book_detail', book_id=review.book.id)

    if request.method == 'POST':
        book_id = review.book.id
        review.delete()
        messages.success(request, "Review deleted.")
        return redirect('book_detail', book_id=book_id)

    return redirect('book_detail', book_id=review.book.id)


# Add a new book
@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)

        if form.is_valid():
            book = form.save(commit=False)
            book.seller = request.user
            book.save()

            return redirect('my_books')
    else:
        form = BookForm()

    return render(request, 'books/add_book.html', {
        'form': form
    })


# Edit your own book
@login_required
def edit_book(request, book_id):
    book = get_object_or_404(
        Book,
        id=book_id,
        seller=request.user
    )

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)

        if form.is_valid():
            form.save()
            return redirect('my_books')
    else:
        form = BookForm(instance=book)

    return render(request, 'books/edit_book.html', {
        'form': form,
        'book': book
    })


# Toggle a book in/out of the user's wishlist (POST only)
@login_required
def toggle_wishlist(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if request.method != 'POST':
        return redirect('book_detail', book_id=book.id)

    item, created = Wishlist.objects.get_or_create(
        user=request.user,
        book=book
    )

    if created:
        messages.success(request, f'"{book.title}" added to your wishlist.')
    else:
        item.delete()
        messages.success(request, f'"{book.title}" removed from your wishlist.')

    # Return to the page the user came from (book card or detail page)
    referer = request.META.get('HTTP_REFERER', '')
    if referer and 'wishlist' not in referer:
        return redirect(referer)
    return redirect('my_wishlist')


# Show the logged-in user's wishlist
@login_required
def my_wishlist(request):
    items = Wishlist.objects.filter(
        user=request.user
    ).select_related('book', 'book__seller').order_by('-created_at')

    return render(request, 'books/my_wishlist.html', {
        'items': items
    })


# Show books added by the logged-in user
@login_required
def my_books(request):
    books = Book.objects.filter(seller=request.user)

    return render(request, 'books/my_books.html', {
        'books': books
    })


# NEW: ML-based smart book search
def smart_book_search(request):
    from django.http import JsonResponse

    query = request.GET.get('q', '').strip()

    results = []

    if query:
        books = list(Book.objects.filter(is_available=True))
        results = smart_search(query, books, top_n=10)

    if request.GET.get('ajax') == '1':
        return JsonResponse({
            'query': query,
            'results': [
                {
                    'id': b.id,
                    'title': b.title,
                    'author': b.author,
                    'category': b.category,
                    'condition': b.condition,
                    'price': str(b.price),
                    'image_url': b.book_image.url if b.book_image else '',
                    'url': f'/books/{b.id}/',
                }
                for b in results
            ],
        })

    return render(request, 'books/smart_search.html', {
        'query': query,
        'results': results,
    })