from dtos.message_dto import MessageDTO, ResponseDTO
from services.ai_service import AIService
from services.ChatStorageService import ChatStorageService

class ChatManager:
    def __init__(self, ai_service: AIService, storage_service: ChatStorageService):
        self._ai_service = ai_service
        self._storage_service = storage_service

    def process_user_message(self, user_id: str, text: str) -> ResponseDTO:
        # obtener de StorageService la sesión activa para este user_id
        active_session = self._storage_service.get_or_create_user_and_session(user_id)
        
        # se pide el historial al StorageService
        current_history = self._storage_service.get_history(user_id)

        # se llama al servicio de IA
        response_text, updated_history = self._ai_service.generate_response(
            user_input=text,
            history=current_history
        )

        # StorageService guarda el nuevo historial de IA
        self._storage_service.save_history(user_id, updated_history)
        
        # Creacion del DTO Canónico con los datos del mensaje
        message_dto = MessageDTO(
            user_id=user_id,
            text=text,
            response_text=response_text 
        )

        # Guardamos el DTO y pasamos la sesión
        self._storage_service.save_message(active_session, message_dto)

        # Devolvemos el DTO de respuesta
        return ResponseDTO(
            success=True,
            message="Respuesta generada con éxito",
            data={"user_message": text, "ai_response": response_text}
        )