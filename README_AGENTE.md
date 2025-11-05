# 🤖 Agente de IA con Herramientas

Este proyecto transforma un chatbot simple en un **Agente de IA** completo que puede usar herramientas externas para realizar tareas específicas.

## 🆕 ¿Qué es un Agente de IA?

Un **Agente de IA** es diferente a un chatbot tradicional:

- **Chatbot**: Solo conversa y responde basándose en su conocimiento
- **Agente**: Puede decidir usar herramientas externas para completar tareas (APIs, bases de datos, cálculos, etc.)

Este agente usa el sistema de **Function Calling** de OpenAI, que permite que el modelo decida cuándo y cómo usar las herramientas disponibles.

## 🎯 Capacidades del Agente

El agente actual puede:

1. ✅ **Mantener conversaciones naturales** (como un chatbot normal)
2. ✅ **Consultar el clima** de cualquier ciudad del mundo usando OpenWeatherMap API
3. ✅ **Decidir automáticamente** cuándo usar cada herramienta según el contexto

## 🛠️ Herramientas Disponibles

### 1. Obtener Clima (`obtener_clima`)

Consulta el clima actual de cualquier ciudad usando la API de OpenWeatherMap.

**Información que proporciona:**
- Temperatura actual (°C)
- Sensación térmica
- Humedad
- Descripción del clima
- Velocidad del viento
- País de la ciudad

**Ejemplos de uso:**
- "¿Qué clima hace en Buenos Aires?"
- "Dime la temperatura de Madrid"
- "¿Está lloviendo en París?"

## 📋 Requisitos

```bash
pip install openai python-dotenv requests
```

## 🔑 Configuración

### 1. Obtener API Keys

#### OpenAI API Key
1. Ve a https://platform.openai.com/api-keys
2. Crea una API key
3. Copia la key

#### Weather API Key (OpenWeatherMap)
1. Regístrate gratis en https://openweathermap.org/api
2. Ve a https://home.openweathermap.org/api_keys
3. Copia tu API key (puede tardar unos minutos en activarse)

### 2. Configurar Variables de Entorno

1. Copia el archivo `.env.example` a `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edita `.env` y agrega tus API keys:
   ```
   OPENAI_API_KEY=tu_clave_openai_aqui
   WEATHER_API_KEY=tu_clave_weather_aqui
   ```

## 🚀 Uso

Ejecuta el agente:

```bash
python "04 - chatbot_openia.py"
```

### Ejemplos de Conversación

```
💬 Tú: Hola, ¿cómo estás?
🤖 Asistente: ¡Hola! Estoy muy bien, gracias por preguntar. ¿En qué puedo ayudarte hoy?

💬 Tú: ¿Qué clima hace en Barcelona?
🔧 Usando herramienta: obtener_clima con argumentos {'ciudad': 'Barcelona'}
🤖 Asistente: En Barcelona, España, el clima actual es de 18°C con cielo despejado...

💬 Tú: ¿Y en Tokio?
🔧 Usando herramienta: obtener_clima con argumentos {'ciudad': 'Tokio'}
🤖 Asistente: En Tokio, Japón, la temperatura es de 22°C...
```

## 🔧 Cómo Funciona el Agente

### Arquitectura del Function Calling

```python
1. Usuario envía mensaje
   ↓
2. Agente analiza el mensaje
   ↓
3. ¿Necesita usar una herramienta?
   ├─ NO  → Responde directamente
   └─ SÍ  → Llama a la función necesaria
            ↓
            Obtiene resultado de la función
            ↓
            Formula respuesta con los datos
```

### Flujo de Ejecución

1. **Definición de Herramientas**: Las funciones se definen en Python y se describen en formato JSON para OpenAI
2. **Envío al Modelo**: El mensaje del usuario se envía junto con las herramientas disponibles
3. **Decisión del Modelo**: GPT-4 decide si necesita usar alguna herramienta
4. **Ejecución**: Si decide usar una herramienta, el agente la ejecuta
5. **Respuesta Final**: El modelo formula una respuesta natural usando los resultados

## 📖 Código Clave

### Definición de una Herramienta

```python
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "obtener_clima",
            "description": "Obtiene el clima actual de una ciudad",
            "parameters": {
                "type": "object",
                "properties": {
                    "ciudad": {
                        "type": "string",
                        "description": "Nombre de la ciudad"
                    }
                },
                "required": ["ciudad"]
            }
        }
    }
]
```

### Llamada con Herramientas

```python
response = openai.chat.completions.create(
    model="gpt-4o-mini",
    messages=self.messages,
    tools=TOOLS,
    tool_choice="auto"  # El modelo decide
)
```

## 🎓 Ejercicios para Estudiantes

### Nivel Básico
1. Modifica el `system_prompt` para cambiar la personalidad del agente
2. Prueba el agente con diferentes ciudades del mundo
3. Observa cómo el modelo decide cuándo usar la herramienta del clima

### Nivel Intermedio
4. Agrega una nueva herramienta para calcular operaciones matemáticas
5. Crea una herramienta que busque información en Wikipedia
6. Implementa un sistema de logging para registrar todas las llamadas a funciones

### Nivel Avanzado
7. Implementa una herramienta que consulte múltiples APIs
8. Crea un sistema de caché para no consultar el clima de la misma ciudad repetidamente
9. Agrega manejo de errores más robusto con reintentos automáticos

## 🆚 Diferencias: Chatbot vs Agente

| Característica | Chatbot (anterior) | Agente (nuevo) |
|----------------|-------------------|----------------|
| Conversación | ✅ | ✅ |
| Usar APIs externas | ❌ | ✅ |
| Tomar decisiones sobre herramientas | ❌ | ✅ |
| Acceso a datos en tiempo real | ❌ | ✅ |
| Ejecutar acciones | ❌ | ✅ |

## 🔮 Próximos Pasos

Ideas para expandir el agente:

- 📧 **Envío de emails** usando SendGrid/Gmail API
- 📊 **Análisis de datos** usando pandas
- 🔍 **Búsqueda web** usando Google Search API
- 📅 **Gestión de calendario** usando Google Calendar API
- 💾 **Base de datos** para guardar información
- 🎨 **Generación de imágenes** usando DALL-E
- 📝 **Resúmenes de documentos** usando LangChain

## 📚 Recursos Adicionales

- [OpenAI Function Calling Guide](https://platform.openai.com/docs/guides/function-calling)
- [OpenWeatherMap API Docs](https://openweathermap.org/api)
- [Python Requests Library](https://requests.readthedocs.io/)

## ⚠️ Notas Importantes

- La API key de OpenWeatherMap gratuita tiene límite de 60 llamadas/minuto
- Las API keys son sensibles, nunca las subas a GitHub (usa `.gitignore` para `.env`)
- El agente usa `gpt-4o-mini` por defecto (más económico)

## 🐛 Solución de Problemas

### "WEATHER_API_KEY no configurada"
- Asegúrate de tener el archivo `.env` con la variable `WEATHER_API_KEY`

### "Ciudad no encontrada"
- Verifica que el nombre de la ciudad esté bien escrito
- Intenta con el nombre en inglés (ej: "Moscow" en lugar de "Moscú")

### La API key de Weather no funciona
- Las nuevas API keys pueden tardar hasta 2 horas en activarse
- Verifica que tu cuenta esté activa en OpenWeatherMap

---

**¡Disfruta experimentando con tu Agente de IA! 🚀**
