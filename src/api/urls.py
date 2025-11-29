from django.urls import path
from .views import (
    ChatAPIView, LoginView, RegisterView, HistoryView,
    LogoutView, NewChatView, SessionListView, ActivateSessionView,
    DeleteSessionView
)

urlpatterns = [
    path('chat/', ChatAPIView.as_view(), name='chat-api'),
    path('login/', LoginView.as_view(), name='api-login'),
    path('register/', RegisterView.as_view(), name='api-register'),
    path('history/', HistoryView.as_view(), name='api-history'),
    path('logout/', LogoutView.as_view(), name='api-logout'),
    path('new_chat/', NewChatView.as_view(), name='api-new-chat'),
    path('sessions/', SessionListView.as_view(), name='api-session-list'),
    path('sessions/activate/<int:session_id>/', ActivateSessionView.as_view(), name='api-session-activate'),
    path('sessions/delete/<int:session_id>/', DeleteSessionView.as_view(), name='api-session-delete'),
]