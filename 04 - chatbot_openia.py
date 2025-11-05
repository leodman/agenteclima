import openai
import os
import json
import requests
from dotenv import load_dotenv

# Cargar las variables del archivo .env
load_dotenv()

# La librería openai buscará esta variable de entorno por defecto
openai.api_key = os.getenv("OPENAI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

print("¡Librería configurada!")

# ========== HERRAMIENTAS DEL AGENTE ==========

def obtener_clima(ciudad: str) -> str:
    """
    Obtiene el clima actual de una ciudad usando OpenWeatherMap API.
    
    Args:
        ciudad: Nombre de la ciudad (ej: "Buenos Aires", "Madrid")
    
    Returns:
        str: Información del clima en formato JSON
    """
    if not WEATHER_API_KEY:
        return json.dumps({"error": "WEATHER_API_KEY no configurada"})
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={ciudad}&appid={WEATHER_API_KEY}&units=metric&lang=es"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            resultado = {
                "ciudad": data["name"],
                "pais": data["sys"]["country"],
                "temperatura": data["main"]["temp"],
                "sensacion_termica": data["main"]["feels_like"],
                "humedad": data["main"]["humidity"],
                "descripcion": data["weather"][0]["description"],
                "viento": data["wind"]["speed"]
            }
            return json.dumps(resultado, ensure_ascii=False)
        else:
            return json.dumps({"error": f"Ciudad no encontrada o error en la API (código: {response.status_code})"})
    
    except Exception as e:
        return json.dumps({"error": f"Error al obtener el clima: {str(e)}"})


# Definición de herramientas para OpenAI (function calling)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "obtener_clima",
            "description": "Obtiene el clima actual de una ciudad específica. Usa esta función cuando el usuario pregunte por el clima, temperatura o condiciones meteorológicas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ciudad": {
                        "type": "string",
                        "description": "El nombre de la ciudad (ej: 'Buenos Aires', 'Madrid', 'New York')"
                    }
                },
                "required": ["ciudad"]
            }
        }
    }
]

# Mapeo de nombres de funciones a sus implementaciones
AVAILABLE_FUNCTIONS = {
    "obtener_clima": obtener_clima
}


class AgenteIA:
    """
    Agente de IA que puede usar herramientas para responder preguntas.
    Actualmente soporta: obtener información del clima de ciudades.
    """
    
    def __init__(self, system_prompt: str):
        """Inicializa el agente con un prompt de sistema."""
        self.messages = [{"role": "system", "content": system_prompt}]
    
    def talk(self, user_message: str) -> str:
        """
        Envía un mensaje de usuario y obtiene una respuesta.
        El agente decidirá automáticamente si usar herramientas.
        """
        self.messages.append({"role": "user", "content": user_message})
        
        # Bucle para manejar múltiples llamadas a funciones si es necesario
        max_iterations = 5  # Evitar bucles infinitos
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Llamar a OpenAI con las herramientas disponibles
            response = openai.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.messages,
                tools=TOOLS,
                tool_choice="auto"  # El modelo decide si usar herramientas
            )
            
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls
            
            # Si no hay llamadas a funciones, devolver la respuesta
            if not tool_calls:
                assistant_response = response_message.content
                self.messages.append({"role": "assistant", "content": assistant_response})
                return assistant_response
            
            # Agregar la respuesta del asistente con las llamadas a funciones
            self.messages.append(response_message)
            
            # Ejecutar cada función solicitada
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                print(f"🔧 Usando herramienta: {function_name} con argumentos {function_args}")
                
                # Ejecutar la función
                if function_name in AVAILABLE_FUNCTIONS:
                    function_response = AVAILABLE_FUNCTIONS[function_name](**function_args)
                else:
                    function_response = json.dumps({"error": f"Función {function_name} no encontrada"})
                
                # Agregar la respuesta de la función al historial
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": function_response
                })
        
        # Si llegamos aquí, se excedió el límite de iteraciones
        return "Lo siento, se excedió el límite de llamadas a funciones. Por favor, intenta reformular tu pregunta."


# --- Punto de entrada de la aplicación ---
if __name__ == "__main__":
    # Crear el agente con un prompt que lo haga amigable y útil
    agente = AgenteIA(
        "Eres un experto docente en python que explica conceptos complejos de manera sencilla. "
        "Puedes responder preguntas generales "
        "y también proporcionar información sobre el clima de ciudades cuando se te solicite. "
        "Cuando uses herramientas, explica brevemente lo que estás haciendo."
    )
    
    print("=" * 60)
    print("🤖 Agente de IA iniciado")
    print("=" * 60)
    print("Puedo ayudarte con:")
    print("  • Conversación general")
    print("  • Consultar el clima de cualquier ciudad")
    print("\nEscribe 'salir' para terminar.")
    print("=" * 60)
    
    while True:
        entrada = input("\n💬 Tú: ")
        if entrada.lower() in ["salir", "exit", "quit"]:
            print("👋 ¡Hasta luego!")
            break
        
        if not entrada.strip():
            continue
        
        respuesta = agente.talk(entrada)
        print(f"\n🤖 Asistente: {respuesta}")