import streamlit as st
import requests


# --- URLs API de Django ---
API_BASE_URL = "http://127.0.0.1:8000/api/"
LOGIN_URL = API_BASE_URL + "login/"
REGISTER_URL = API_BASE_URL + "register/"
CHAT_URL = API_BASE_URL + "chat/"
HISTORY_URL = API_BASE_URL + "history/"
LOGOUT_URL = API_BASE_URL + "logout/"
NEW_CHAT_URL = API_BASE_URL + "new_chat/"
SESSION_LIST_URL = API_BASE_URL + "sessions/"
ACTIVATE_SESSION_URL = API_BASE_URL + "sessions/activate/{session_id}/"
DELETE_SESSION_URL = API_BASE_URL + "sessions/delete/{session_id}/"

# --- Configuración de la Página ---
st.set_page_config(
    page_title="Chat IA (Django)",
    page_icon="🤖"
)
st.title("🤖 Chat IA")

# --- Lógica de Estado de Sesión ---
if 'token' not in st.session_state:
    st.session_state.token = None 
    st.session_state.username = "" 
    st.session_state.messages = []
    st.session_state.sessions = []
    st.session_state.page = "login"
    

# --- Funciones de API ---

def load_session_list(token):
    try:
        headers = {"Authorization": f"Token {token}"}
        response = requests.get(SESSION_LIST_URL, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                st.session_state.sessions = data.get("sessions", [])
            else:
                st.error("No se pudo cargar la lista de sesiones.")
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión al cargar sesiones: {e}")

def load_active_chat_history(token):
    try:
        headers = {"Authorization": f"Token {token}"}
        response = requests.get(HISTORY_URL, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                st.session_state.messages = data.get("history", [])
            else:
                st.error("No se pudo cargar el historial.")
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión al cargar historial: {e}")

def do_login(username, password):
    try:
        response = requests.post(LOGIN_URL, json={"username": username, "password": password})
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                st.session_state.token = data.get("token")
                st.session_state.username = data.get("username")
                load_active_chat_history(st.session_state.token) 
                load_session_list(st.session_state.token)
                st.rerun()
            else:
                st.error(data.get("message", "Error desconocido del API."))
        elif response.status_code == 400:
            st.error("Usuario o contraseña incorrectos.")
        else:
            st.error(f"Error del servidor: {response.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión: {e}")

def do_register(username, email, password):
    try:
        payload = {"username": username, "email": email, "password": password}
        response = requests.post(REGISTER_URL, json=payload)
        if response.status_code == 201:
            data = response.json()
            if data.get("success"):
                st.success(data.get("message"))
                st.session_state.page = "login"
            else:
                st.error(data.get("message", "Error desconocido del API."))
        elif response.status_code == 400:
            data = response.json()
            st.error(data.get("message", "Error en el registro. ¿Usuario ya existe?"))
        else:
            st.error(f"Error del servidor: {response.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión: {e}")

def do_logout():
    try:
        headers = {"Authorization": f"Token {st.session_state.token}"}
        requests.post(LOGOUT_URL, headers=headers)
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión al cerrar sesión: {e}")
    
    # Limpeza del estado local
    st.session_state.token = None
    st.session_state.username = ""
    st.session_state.messages = []
    st.session_state.sessions = []
    st.rerun()

def do_new_chat():
    try:
        headers = {"Authorization": f"Token {st.session_state.token}"}
        response = requests.post(NEW_CHAT_URL, headers=headers)
        if response.status_code == 201:
            st.success("Nueva conversación iniciada.")
            st.session_state.messages = [] 
            load_session_list(st.session_state.token)
        else:
            st.error("No se pudo iniciar una nueva conversación.")
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión: {e}")

def do_activate_session(session_id):
    try:
        headers = {"Authorization": f"Token {st.session_state.token}"}
        url = ACTIVATE_SESSION_URL.format(session_id=session_id)
        response = requests.post(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                st.session_state.messages = data.get("history", [])
                load_session_list(st.session_state.token)
                st.rerun()
            else:
                st.error("No se pudo activar la sesión.")
        else:
            st.error(f"Error al activar sesión: {response.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión: {e}")

def do_delete_session(session_id):
    try:
        headers = {"Authorization": f"Token {st.session_state.token}"}
        url = DELETE_SESSION_URL.format(session_id=session_id)
        response = requests.delete(url, headers=headers)
        if response.status_code == 200:
            st.toast("Conversación eliminada.", icon="🗑️")
            load_session_list(st.session_state.token)
            load_active_chat_history(st.session_state.token)
            st.rerun()
        else:
            st.error(f"Error al eliminar sesión: {response.status_code}")
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión: {e}")

        
# --- LÓGICA DE NAVEGACIÓN (LOGIN/REGISTRO) ---
if not st.session_state.token:
    page = st.sidebar.radio("Navegación", ["Iniciar Sesión", "Registrarse"],
                            index=0 if st.session_state.page == "login" else 1)
    
    if page == "Iniciar Sesión":
        st.session_state.page = "login"
        st.header("Iniciar Sesión")
        with st.form("login_form"):
            username = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            submitted = st.form_submit_button("Entrar")
            if submitted:
                if not username or not password:
                    st.error("Por favor, rellena todos los campos.")
                else:
                    do_login(username, password)
    
    else: 
        st.session_state.page = "register"
        st.header("Crear Cuenta")
        with st.form("register_form"):
            username = st.text_input("Usuario")
            email = st.text_input("Email")
            password = st.text_input("Contraseña", type="password")
            submitted = st.form_submit_button("Registrarse")
            if submitted:
                if not username or not password or not email:
                    st.error("Por favor, rellena todos los campos.")
                else:
                    do_register(username, email, password)

# --- si el usuario esta logeado ---
else:
    # --- BARRA LATERAL (SIDEBAR) CON LISTA DE CHATS ---
    st.sidebar.success(f"Conectado como: {st.session_state.username}")
    
    if st.sidebar.button("Nueva Conversación"):
        do_new_chat()

    if st.sidebar.button("Cerrar Sesión"):
        do_logout()

    st.sidebar.divider()
    st.sidebar.header("Historial de Chats")
    
    active_session_title = ""
    
    if not st.session_state.sessions:
        st.sidebar.caption("No hay chats guardados.")
    else:
        for session in st.session_state.sessions:
            session_id = session.get("id")
            title = session.get("title", f"Chat {session_id}")
            is_active = session.get("is_active")
            
            if is_active:
                title = f"▶ {title}"
                active_session_title = session.get("title", "")
            
            col1, col2 = st.sidebar.columns([0.8, 0.2])
            with col1:
                if st.button(title, key=f"session_{session_id}", use_container_width=True):
                    if not is_active:
                        do_activate_session(session_id)
            with col2:
                if st.button("🗑️", key=f"delete_{session_id}", use_container_width=True):
                    do_delete_session(session_id)
    # --- FIN DE LA BARRA LATERAL ---


    # --- INTERFAZ PRINCIPAL DEL CHAT ---
    st.caption(f"Usando modelo: facebook/blenderbot-400M-distill")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Escribe tu mensaje...")

    if prompt:
        headers = { "Authorization": f"Token {st.session_state.token}" }
        payload = { "text": prompt }

        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("Pensando..."):
            try:
                response = requests.post(CHAT_URL, headers=headers, json=payload)
                response.raise_for_status()
                response_data = response.json()
                
                if response_data.get("success"):
                    ai_response = response_data.get("data", {}).get("ai_response", "No pude generar una respuesta.")
                    st.session_state.messages.append({"role": "assistant", "content": ai_response})
                    
                    with st.chat_message("assistant"):
                        st.markdown(ai_response)

                    
                    if active_session_title == "Chat vacío":
                        load_session_list(st.session_state.token)
                        st.rerun()
                        
                else:
                    st.error(response_data.get("message", "Error del backend."))
            except requests.exceptions.RequestException as e:
                st.error(f"Error al conectar con la API: {e}")