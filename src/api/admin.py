from django.contrib import admin
from .models import Sesion, Mensaje

@admin.register(Sesion)
class SesionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'start_time', 'is_active')
    list_filter = ('is_active', 'start_time')
    search_fields = ('user__username',)

@admin.register(Mensaje)
class MensajeAdmin(admin.ModelAdmin):
    list_display = ('id', 'sesion', 'user_text_snippet', 'timestamp')
    list_filter = ('timestamp',)
    search_fields = ('user_text', 'ai_response')

    def user_text_snippet(self, obj):
        return obj.user_text[:50] + "..."
    user_text_snippet.short_description = 'Mensaje de Usuario'