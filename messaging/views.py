from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from core.models import Notification
from .models import Message


# Show chat between two users
@login_required
def chat(request, user_id):

    other_user = get_object_or_404(User, id=user_id)

    if other_user == request.user:
        return redirect('home')

    messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).order_by('sent_at')

    # Mark received messages as read
    Message.objects.filter(
        sender=other_user,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)

    if request.method == 'POST':
        message_text = request.POST.get('message', '').strip()

        if message_text:
            Message.objects.create(
                sender=request.user,
                receiver=other_user,
                message=message_text
            )

            # Notify the recipient about the new message
            Notification.objects.create(
                user=other_user,
                message=f'{request.user.username} sent you a message.',
                link=f'/messaging/{request.user.id}/'
            )

        return redirect('chat', user_id=other_user.id)

    return render(request, 'messaging/chat.html', {
        'other_user': other_user,
        'messages': messages
    })