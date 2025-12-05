from dtos.message_dto import MessageDTO
from api.models import Sesion, Mensaje
from django.contrib.auth.models import User
from django.db import transaction

class ChatStorageService:
    """
    Encapsula toda la persistencia (Servicio de Entidad).
    Utiliza el ORM de Django para interactuar con la base de datos.
    """
    def __init__(self):
        print("[StorageService] Inicializado (usando Base de Datos).")

    @transaction.atomic
    def get_or_create_user_and_session(self, user_id_str: str) -> Sesion:
        # Obtener o crear el objeto User de Django
        user, _ = User.objects.get_or_create(username=user_id_str)
        # Obtener o crear la Sesion activa para ese usuario
        sesion, created = Sesion.objects.get_or_create(
            user=user, 
            is_active=True
        )
        
        if created:
            # Uso de .exclude() para no desactivar la que acabamos de crear.
            Sesion.objects.filter(user=user, is_active=True).exclude(pk=sesion.pk).update(is_active=False)
            print(f"[StorageService] Nueva sesión {sesion.id} creada para '{user.username}'.")
        else:
            # Si 'created' es False, significa que encontramos la sesión activa.
            print(f"[StorageService] Sesión activa {sesion.id} encontrada para '{user.username}'.")
        
        return sesion

    def save_message(self, sesion: Sesion, message_dto: MessageDTO):
        mensaje = Mensaje.objects.create(
            sesion=sesion,
            user_text=message_dto.text,
            ai_response=message_dto.response_text
        )
        print(f"[StorageService] Mensaje {mensaje.id} guardado en BD (Sesión {sesion.id}).")

    def get_history(self, user_id: str):
        """
        Recupera el historial de conversación para la IA.
        El modelo AI actual (Blenderbot) no usa historial.
        Si lo usara, aquí se consultaría la BD.
        """
        # AIService actual no usa el historial, así que devuelve None.
        return None

    def save_history(self, user_id: str, history):
        """
        Guarda el historial actualizado de la IA.
        Esto es un "Servicio de Memoria".
        """
        # AIService actual no devuelve historial, así que esta función no hace nada.
        pass