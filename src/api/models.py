from django.db import models
# modelo de Usuario que ya trae Django
from django.contrib.auth.models import User

class Sesion(models.Model):
    # Si se borra un User, se borran todas sus sesiones.
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sesiones")
    start_time = models.DateTimeField(auto_now_add=True)
    # Un booleano para saber si esta es la sesión activa de un usuario.
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Sesión ({self.id}) de {self.user.username}"

class Mensaje(models.Model):
    # Si se borra una Sesion, se borran todos sus mensajes.
    sesion = models.ForeignKey(Sesion, on_delete=models.CASCADE, related_name="mensajes")
    
    # El texto que envió el usuario
    user_text = models.TextField()
    # El texto que respondió la IA
    ai_response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Mensaje ({self.id}) en Sesión {self.sesion.id}"