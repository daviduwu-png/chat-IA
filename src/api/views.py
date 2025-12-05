from django.shortcuts import render
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from .models import Sesion, Mensaje

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
#imports para autenticacion
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication


# servicios agnósticos
from services.ai_service import AIService
from services.ChatStorageService import ChatStorageService
from services.ChatManagerService import ChatManager

# --- Inyección de Dependencias ---
ai_service_instance = AIService()
storage_service_instance = ChatStorageService()
chat_manager_instance = ChatManager(
    ai_service=ai_service_instance,
    storage_service=storage_service_instance
)



class RegisterView(APIView):
    """
    Endpoint (Capa No Agnóstica) para registrar un nuevo usuario.
    """
    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        email = request.data.get("email")

        if not username or not password or not email:
            return Response(
                {"success": False, "message": "Faltan campos 'username', 'password' o 'email'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # create_user para hashear el password correctamente
            user = User.objects.create_user(username=username, email=email, password=password)
            # Creacion del token de autenticación
            Token.objects.create(user=user)
            
            return Response(
                {"success": True, "message": "Usuario creado con éxito. Ahora puedes iniciar sesión."},
                status=status.HTTP_201_CREATED
            )
        except IntegrityError:
            return Response(
                {"success": False, "message": "Ese nombre de usuario ya existe."},
                status=status.HTTP_400_BAD_REQUEST
            )

class LoginView(ObtainAuthToken):
    """
    Endpoint (Capa No Agnóstica) para el login.
    Hereda de 'ObtainAuthToken' de DRF.
    Espera un POST con 'username' y 'password'.
    Devuelve un 'token' si es exitoso.
    """
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'success': True,
            'token': token.key,
            'user_id': user.pk,
            'username': user.username
        })


class HistoryView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        try:
            sesion_activa = Sesion.objects.get(user=user, is_active=True)
            mensajes = Mensaje.objects.filter(sesion=sesion_activa).order_by('timestamp') 
            
            historial = []
            for msg in mensajes:
                historial.append({"role": "user", "content": msg.user_text})
                historial.append({"role": "assistant", "content": msg.ai_response})
                
            return Response({"success": True, "history": historial})
        except Sesion.DoesNotExist:
            return Response({"success": True, "history": []})
        except Exception as e:
            return Response({"success": False, "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ChatAPIView(APIView):
    """
    Capa No Agnóstica.
    1. Recibir datos de la petición HTTP.
    2. Llamar al servicio de negocio (`ChatManager`).
    3. Devolver una respuesta HTTP.
    """

    # Solo usuarios con un Token válido pueden usarlo.
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user 
        text = request.data.get("text")

        if not text:
            error_dto = {"success": False, "message": "Falta el campo 'text'"}
            return Response(error_dto, status=status.HTTP_400_BAD_REQUEST)

        # Llama a la capa agnóstica para hacer el trabajo real
        response_dto = chat_manager_instance.process_user_message(user.username, text)

        # Devuelve el resultado del DTO como un JSON
        return Response(response_dto.__dict__)
    

class SessionListView(APIView):
    """
    Endpoint (Servicio de Entidad) para listar todas
    las sesiones de un usuario.
    """
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            # Obtener todas las sesiones del usuario, ordenadas por la más reciente
            sesiones = Sesion.objects.filter(user=request.user).order_by('-start_time')
            
            # Formateo de datos para el frontend
            data = []
            for s in sesiones:
                # primer mensaje como título
                primer_mensaje = s.mensajes.order_by('timestamp').first()
                titulo = primer_mensaje.user_text[:30] + "..." if primer_mensaje else "Chat vacío"
                
                data.append({
                    "id": s.id,
                    "start_time": s.start_time.strftime("%Y-%m-%d %H:%M"),
                    "is_active": s.is_active,
                    "title": titulo
                })
                
            return Response({"success": True, "sessions": data})
        except Exception as e:
            return Response(
                {"success": False, "message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ActivateSessionView(APIView):
    """
    Endpoint (Servicio de Negocio) para activar una sesión antigua.
    """
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, session_id):
        try:
            with transaction.atomic():
                # 1. Desactivar todas las sesiones
                Sesion.objects.filter(user=request.user).update(is_active=False)
                
                # 2. Activar la sesión seleccionada
                target_session = Sesion.objects.get(user=request.user, pk=session_id)
                target_session.is_active = True
                target_session.save()
                
                # 3. Devolver el historial de la sesión recién activada
                mensajes = target_session.mensajes.all().order_by('timestamp')
                historial = []
                for msg in mensajes:
                    historial.append({"role": "user", "content": msg.user_text})
                    historial.append({"role": "assistant", "content": msg.ai_response})
                
                return Response({"success": True, "history": historial})

        except Sesion.DoesNotExist:
            return Response(
                {"success": False, "message": "Sesión no encontrada."},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"success": False, "message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
class DeleteSessionView(APIView):
    """
    Endpoint (Servicio de Entidad) para eliminar una sesión.
    """
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request, session_id):
        try:
            with transaction.atomic():
                # 1. Encontrar la sesión que se va a borrar
                target_session = Sesion.objects.get(user=request.user, pk=session_id)
                was_active = target_session.is_active
                
                # 2. Borrar la sesión
                target_session.delete()
                
                # 3. Si la sesión borrada era la activa,
                #    debemos asignar una nueva sesión activa.
                if was_active:
                    # 4. Buscar la sesión más reciente que quede
                    newest_remaining = Sesion.objects.filter(user=request.user).order_by('-start_time').first()
                    if newest_remaining:
                        # 5. Y activarla
                        newest_remaining.is_active = True
                        newest_remaining.save()
                
                return Response(
                    {"success": True, "message": "Sesión eliminada."},
                    status=status.HTTP_200_OK
                )
        except Sesion.DoesNotExist:
            return Response(
                {"success": False, "message": "Sesión no encontrada."},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"success": False, "message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        

class LogoutView(APIView):
    """
    Endpoint (Capa No Agnóstica) para cerrar sesión.
    Desactiva la sesión activa y borra el token.
    """
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            # 1. Desactivar la sesión activa
            Sesion.objects.filter(user=request.user, is_active=True).update(is_active=False)
            
            # 2. Borrar el token del usuario
            request.user.auth_token.delete()
            
            return Response(
                {"success": True, "message": "Sesión cerrada con éxito."},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {"success": False, "message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class NewChatView(APIView):
    """
    Endpoint (Capa No Agnóstica) para crear una nueva sesión de chat.
    Desactiva la sesión antigua y crea una nueva activa.
    """
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            # 1. Desactivar todas las sesiones activas de este usuario
            Sesion.objects.filter(user=request.user, is_active=True).update(is_active=False)
            
            # 2. Crear una nueva sesión activa
            Sesion.objects.create(user=request.user, is_active=True)
            
            return Response(
                {"success": True, "message": "Nueva conversación iniciada."},
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response(
                {"success": False, "message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )