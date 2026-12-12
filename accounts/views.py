from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .models import UserProfile
from .forms import RegisterForm, ProfileForm


# User Registration
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)

            login(request, user)
            return redirect('home')

    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


# User Login
def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        return render(request, 'accounts/login.html', {
            'error': 'Invalid username or password.'
        })

    return render(request, 'accounts/login.html')


# User Logout
@login_required
def logout_user(request):
    logout(request)
    return redirect('home')


# User Profile
@login_required
def profile(request):
    from books.models import Book, Wishlist
    from orders.models import Order
    from exchanges.models import ExchangeRequest
    from django.db.models import Q

    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    stats = {
        'books_count': Book.objects.filter(seller=request.user).count(),
        'orders_count': Order.objects.filter(Q(buyer=request.user) | Q(seller=request.user)).count(),
        'exchanges_count': ExchangeRequest.objects.filter(Q(requester=request.user) | Q(receiver=request.user)).count(),
        'wishlist_count': Wishlist.objects.filter(user=request.user).count(),
    }

    return render(request, 'accounts/profile.html', {
        'profile': user_profile,
        'stats': stats,
    })


# Edit User Profile
@login_required
def edit_profile(request):
    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=user_profile
        )

        if form.is_valid():
            form.save()
            return redirect('profile')

    else:
        form = ProfileForm(instance=user_profile)

    return render(request, 'accounts/edit_profile.html', {
        'form': form
    })