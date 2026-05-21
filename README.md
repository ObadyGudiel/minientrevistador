# Mi_Entrevistador

**Mi_Entrevistador** es una aplicación web de inteligencia artificial para realizar entrevistas técnicas simuladas por voz.

El sistema permite cargar el CV de un candidato y una descripción del puesto, analizar la información con OpenAI API, generar preguntas técnicas personalizadas, registrar respuestas, guardar la información en PostgreSQL y generar un reporte final estructurado del candidato.

---

## Proyecto académico

El objetivo es desarrollar una aplicación web funcional que integre:

- Frontend web
- Backend
- Uso de LLM
- Structured output
- RAG
- Embeddings
- Búsqueda semántica
- Persistencia básica
- Simulación de entrevista por voz
- Reporte final del candidato

---

## Tecnologías utilizadas

### Frontend

- React
- Vite
- Axios
- Web Speech API
- SpeechSynthesis

### Backend

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- OpenAI API
- PyPDF
- NumPy
- python-dotenv
- psycopg2-binary

### Base de datos

- PostgreSQL

---

## Funcionalidades principales

- Carga de CV en formato PDF.
- Carga de descripción del puesto.
- Extracción de texto del CV.
- División del contenido en fragmentos.
- Generación de embeddings con OpenAI.
- Almacenamiento de información en PostgreSQL.
- Búsqueda semántica básica tipo RAG.
- Generación de preguntas técnicas personalizadas.
- Simulación de entrevista por voz.
- Transcripción de respuestas desde el navegador.
- Memoria básica de conversación.
- Generación de reporte final estructurado.
- Consulta de datos guardados en PostgreSQL.

---

## Estructura del proyecto

```txt
Mi_Entrevistador/
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── .env
│   ├── .env.example
│   └── uploads/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── App.css
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

---

## Requisitos previos

Antes de ejecutar el proyecto, debes tener instalado:

- Python 3.10 o superior
- Node.js
- npm
- PostgreSQL
- Visual Studio Code
- Una API Key de OpenAI


## 1. Crear la base de datos en PostgreSQL

Abre **pgAdmin** o **SQL Shell** y crea la base de datos:

```sql
CREATE DATABASE mientrevistador;
```

La base de datos debe llamarse:

```txt
mientrevistador
```

---

## 2. Configurar el backend

Entra a la carpeta del backend:

```bash
cd backend
```

Crea un entorno virtual:

```bash
python -m venv venv
```

Activa el entorno virtual en Windows:

```bash
.\venv\Scripts\activate
```

Instala las dependencias:

```bash
pip install -r requirements.txt
```

Si no existe el archivo `requirements.txt`, instala manualmente:

```bash
pip install fastapi uvicorn python-dotenv sqlalchemy psycopg2-binary openai python-multipart pypdf numpy
```

Luego genera el archivo de dependencias:

```bash
pip freeze > requirements.txt
```

---

## 3. Configurar variables de entorno

Dentro de la carpeta `backend`, crea un archivo llamado:

```txt
.env
```

Agrega el siguiente contenido:

```env
OPENAI_API_KEY=TU_API_KEY_DE_OPENAI
OPENAI_MODEL=gpt-4.1-mini
EMBEDDING_MODEL=text-embedding-3-small

DATABASE_URL=postgresql+psycopg2://postgres:TU_PASSWORD@127.0.0.1:5432/mientrevistador
```

Debes cambiar:

```txt
TU_API_KEY_DE_OPENAI
TU_PASSWORD
```

por tus datos reales.

Ejemplo:

```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4.1-mini
EMBEDDING_MODEL=text-embedding-3-small

DATABASE_URL=postgresql+psycopg2://postgres:123456@127.0.0.1:5432/mientrevistador
```

---

## Nota si la contraseña de PostgreSQL tiene @

Si tu contraseña tiene el símbolo:

```txt
@
```

debes reemplazarlo por:

```txt
%40
```

Ejemplo:

```txt
Contraseña real: clave123@
Contraseña en la URL: clave123%40
```

La conexión quedaría así:

```env
DATABASE_URL=postgresql+psycopg2://postgres:clave123%40@127.0.0.1:5432/mientrevistador
```

---

## 5. Crear archivo .env.example

Dentro de `backend`, crea un archivo llamado:

```txt
.env.example
```

Pega esto:

```env
OPENAI_API_KEY=coloca_tu_api_key
OPENAI_MODEL=gpt-4.1-mini
EMBEDDING_MODEL=text-embedding-3-small

DATABASE_URL=postgresql+psycopg2://postgres:tu_password@127.0.0.1:5432/mientrevistador
```

Este archivo sí se puede subir a GitHub porque no contiene datos reales.

---

## 6. Ejecutar el backend

Abre una terminal en Visual Studio Code y entra a la carpeta del backend:

```bash
cd backend
```

Activa el entorno virtual:

```bash
.\venv\Scripts\activate
```

Ejecuta el servidor de FastAPI:

```bash
uvicorn main:app --reload
```

Si todo está correcto, el backend se ejecutará en:

```txt
http://127.0.0.1:8000
```

Puedes probarlo abriendo en el navegador:

```txt
http://127.0.0.1:8000
```

También puedes abrir la documentación automática de FastAPI:

```txt
http://127.0.0.1:8000/docs
```

---

## 7. Verificar tablas en PostgreSQL

Cuando el backend se ejecute correctamente, se crearán automáticamente las siguientes tablas:

```txt
interviews
document_chunks
messages
reports
```

Puedes revisarlas desde pgAdmin:

```txt
Databases > mientrevistador > Schemas > public > Tables
```

También puedes ejecutar esta consulta en PostgreSQL:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public';
```

---

## 8. Configurar el frontend

Abre otra terminal en Visual Studio Code.

Desde la raíz del proyecto entra a la carpeta frontend:

```bash
cd frontend
```

Instala las dependencias:

```bash
npm install
```

---

## 9. Ejecutar el frontend

Desde la carpeta `frontend`, ejecuta:

```bash
npm run dev
```

El sistema mostrará una URL parecida a esta:

```txt
http://localhost:5173
```

Abre esa URL en Google Chrome.

---

## 10. Cómo ejecutar todo el proyecto

Para correr el proyecto necesitas abrir **dos terminales** en Visual Studio Code.

---

### Terminal 1: Backend

```bash
cd backend
.\venv\Scripts\activate
uvicorn main:app --reload
```

El backend quedará activo en:

```txt
http://127.0.0.1:8000
```

---

### Terminal 2: Frontend

```bash
cd frontend
npm install
npm run dev
```

El frontend quedará activo en:

```txt
http://localhost:5173
```

---

## Orden correcto para ejecutar

1. Encender PostgreSQL.
2. Ejecutar el backend.
3. Ejecutar el frontend.
4. Abrir el navegador en:

```txt
http://localhost:5173
```

---

## 11. Cómo usar la aplicación

1. Abre el frontend en Google Chrome.
2. Carga un CV en formato PDF.
3. Escribe o pega la descripción del puesto.
4. Presiona el botón **Iniciar entrevista**.
5. El sistema generará una pregunta técnica.
6. Presiona **Iniciar micrófono** para responder por voz.
7. Cuando termines de hablar, presiona **Detener micrófono**.
8. Revisa la transcripción.
9. Presiona **Enviar respuesta**.
10. Después de varias preguntas, el sistema generará el reporte final del candidato.

---

## 12. Ejemplo de descripción de puesto

Puedes usar este texto para probar:

```txt
Se busca Desarrollador Backend Junior con conocimientos en Python, FastAPI, PostgreSQL, APIs REST, SQLAlchemy, Git y consumo de APIs externas. Se valoran conocimientos básicos de inteligencia artificial, embeddings, RAG y desarrollo de aplicaciones web con frontend en React.
```

Otro ejemplo:

```txt
Se busca Analista de Datos Junior con conocimientos en Python, SQL, PostgreSQL, Power BI y manejo de bases de datos relacionales. La persona será responsable de extraer, limpiar y analizar datos para generar reportes e indicadores que apoyen la toma de decisiones. Se valoran conocimientos en pandas, visualización de datos, consultas SQL, creación de dashboards y conceptos básicos de inteligencia artificial aplicada al análisis de datos.
```

---

## 13. Endpoints principales del backend

### Verificar backend

```txt
GET /
```

### Crear entrevista

```txt
POST /interviews
```

Recibe:

- CV en PDF
- Descripción del puesto

### Enviar respuesta

```txt
POST /interviews/{interview_id}/answer
```

Ejemplo de body:

```json
{
  "answer": "Respuesta del candidato"
}
```

### Obtener reporte

```txt
GET /interviews/{interview_id}/report
```

---

## 14. Consultas útiles en PostgreSQL

### Ver base de datos actual

```sql
SELECT current_database();
```

### Ver todas las tablas

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public';
```

### Ver entrevistas

```sql
SELECT * FROM interviews;
```

### Ver mensajes

```sql
SELECT * FROM messages;
```

### Ver fragmentos del CV

```sql
SELECT id, interview_id, source, content
FROM document_chunks;
```

### Ver reportes

```sql
SELECT * FROM reports;
```

### Ver entrevista con mensajes

```sql
SELECT 
    i.id AS entrevista_id,
    i.candidate_name,
    i.status,
    i.question_count,
    m.role,
    m.content
FROM interviews i
LEFT JOIN messages m ON i.id = m.interview_id
ORDER BY i.id, m.id;
```

---

## 15. Limpiar datos de prueba

Si deseas borrar las pruebas realizadas, ejecuta:

```sql
DELETE FROM reports;
DELETE FROM messages;
DELETE FROM document_chunks;
DELETE FROM interviews;
```

---

## 16. Archivo .gitignore

En la raíz del proyecto debe existir un archivo llamado:

```txt
.gitignore
```

Con este contenido:

```gitignore
# Python
backend/venv/
backend/__pycache__/
backend/uploads/
backend/.env

# Node
frontend/node_modules/
frontend/dist/

# Sistema
.DS_Store
Thumbs.db
```

---

## 17. Seguridad

No se debe subir el archivo `.env` al repositorio porque contiene información sensible como:

- API Key de OpenAI
- Contraseña de PostgreSQL

Solo debe subirse el archivo:

```txt
.env.example
```

---

## 18. Problemas comunes

### Error de conexión a PostgreSQL

Verifica que PostgreSQL esté encendido.

En Windows puedes revisar el servicio en:

```txt
services.msc
```

Busca el servicio de PostgreSQL y asegúrate de que esté iniciado.

También verifica que la base de datos exista:

```sql
SELECT current_database();
```

---

### Error con contraseña que contiene @

Si tu contraseña tiene `@`, reemplázala por `%40` en la variable `DATABASE_URL`.

Ejemplo:

```env
DATABASE_URL=postgresql+psycopg2://postgres:clave123%40@127.0.0.1:5432/mientrevistador
```

---

### Error model_not_found

Si aparece un error relacionado con el modelo de OpenAI, cambia en `.env`:

```env
OPENAI_MODEL=gpt-4.1-mini
```

por:

```env
OPENAI_MODEL=gpt-4o-mini
```

Después reinicia el backend.

---

### El micrófono no funciona

Usa Google Chrome y permite el acceso al micrófono cuando el navegador lo solicite.

También verifica que el navegador esté abierto en:

```txt
http://localhost:5173
```

---

### El frontend no conecta con el backend

Verifica que el backend esté corriendo en:

```txt
http://127.0.0.1:8000
```

Y que en el archivo `App.jsx` esté configurada esta URL:

```js
const API_URL = "http://127.0.0.1:8000";
```

---

## 19. Comandos rápidos

### Backend

```bash
cd backend
.\venv\Scripts\activate
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

---

## 20. Descripción técnica del flujo

El sistema funciona de la siguiente manera:

1. El usuario carga el CV del candidato.
2. El usuario ingresa la descripción del puesto.
3. El backend extrae el texto del PDF.
4. El texto se divide en fragmentos.
5. OpenAI genera embeddings para cada fragmento.
6. Los fragmentos y embeddings se guardan en PostgreSQL.
7. El sistema recupera contexto relevante del CV y la vacante.
8. El modelo genera una pregunta técnica personalizada.
9. El candidato responde por voz o texto.
10. La respuesta se guarda en la base de datos.
11. El sistema genera nuevas preguntas.
12. Al finalizar, se genera un reporte final estructurado.

---

## 21. Posibles mejoras futuras

- Implementar autenticación con JWT.
- Agregar roles de usuario, como administrador y reclutador.
- Usar pgvector para búsqueda vectorial avanzada en PostgreSQL.
- Agregar LangGraph para manejar workflows con estado.
- Guardar audio real de las entrevistas.
- Transcribir audio desde el backend usando OpenAI Whisper.
- Exportar el reporte final en PDF.
- Agregar historial de entrevistas.
- Crear dashboard de candidatos evaluados.

---

## 22. Autor

Proyecto desarrollado por el **Grupo 3**.

---

## 23. Nombre del proyecto

```txt
Mi_Entrevistador
```

Aplicación web de IA para entrevistas técnicas personalizadas con OpenAI API, PostgreSQL, FastAPI y React.