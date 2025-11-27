# 🖥️ Sistema de Gestión de Equipos de TI – Universidad Pública

Aplicación web para la gestión integral de **proveedores, equipos de TI y mantenimientos** en una universidad pública, desarrollada como **examen de laboratorio de la Unidad II**.

El proyecto demuestra el uso de:
- Arquitectura basada en **microservicios**
- **Streamlit** como frontend
- **Supabase (PostgreSQL)** como base de datos en la nube
- Despliegue con **Docker** y **Docker Compose**
- Uso de automatización / agentes para tareas de mantenimiento y alertas

---

## 🎯 Objetivo del proyecto

Este sistema tiene como propósito:

- Gestionar de forma centralizada los **equipos de TI** de una universidad pública.
- Registrar y controlar **proveedores, compras, contratos y mantenimientos**.
- Proveer **dashboards y reportes** para la toma de decisiones.
- Demostrar competencias profesionales en **Ingeniería de Sistemas**:
  - Diseño e implementación de aplicaciones web.
  - Manejo de bases de datos en la nube.
  - Arquitectura de microservicios.
  - Despliegue en **GitHub** y **Docker en la nube**.

También cumple con el enunciado del examen:
- Código versionado en **GitHub**.
- Despliegue con **Docker Compose**.
- Conexión a **Supabase (PostgreSQL)**.
- Evidencias de tablas, pantallas y despliegue en la nube.

---

## 🧱 Stack Tecnológico

- 🐍 **Lenguaje:** Python
- 🎨 **Frontend:** Streamlit
- ⚙️ **Backend:** Microservicios en Python (API REST)
- 🗄️ **Base de datos:** Supabase (PostgreSQL)
- 🐳 **Contenedores:** Docker
- 🧩 **Orquestación:** Docker Compose
- 💾 **Control de versiones:** Git + GitHub

---

## 🗂️ Arquitectura del Sistema

Arquitectura orientada a **microservicios**, con separación lógica por dominios:

- 🔹 Microservicio de **Gestión de Proveedores**
- 🔹 Microservicio de **Gestión de Equipos**
- 🔹 Microservicio de **Mantenimiento**
- 🔹 Microservicio de **Reportes**
- 🔹 **API Gateway / Backend principal**
- 🔹 **Frontend** en Streamlit

Cada microservicio expone endpoints REST y se conecta a **Supabase** usando credenciales seguras vía variables de entorno.

Estructura general del repositorio:

ti-management-app/
├── backend/
│ ├── main.py # API principal / API Gateway
│ ├── routes/ # Rutas por dominio (equipos, proveedores, mantenimientos)
│ ├── services/ # Lógica de negocio
│ ├── models/ # Esquemas y modelos de datos
│ ├── config.py # Configuración de Supabase y entorno
│ ├── requirements.txt
│ └── .env # Variables de entorno (no se sube a GitHub)
├── frontend/
│ ├── app.py # App principal de Streamlit
│ ├── pages/ # Páginas: dashboard, proveedores, equipos, mantenimiento, reportes
│ ├── utils/ # Utilidades (generación de reportes, etc.)
│ ├── requirements.txt
│ └── .env # Variables de entorno (no se sube a GitHub)
├── docker-compose.yml # Orquestación de servicios con Docker Compose
├── README.md # Documentación del proyecto
└── ...


---

## ⚙️ Funcionalidades Core

### 🧾 1. Gestión de Proveedores

- Registro de proveedores de TI (razón social, RUC, contacto, servicios ofrecidos).
- Actualización y consulta de información.
- Historial de compras y contratos por proveedor.

### 💻 2. Gestión de Equipos de TI

- Inventario completo de equipos de TI:
  - Tipo de equipo, marca, modelo, serie, fecha de compra.
- Historial por equipo:
  - Compras, asignaciones, movimientos.
- Ubicación física actual e histórica.
- Estado operativo (operativo, en mantenimiento, dado de baja, etc.).

### 🛠️ 3. Gestión de Mantenimiento

- Registro de mantenimientos:
  - Preventivos y correctivos.
- Calendario de mantenimientos programados.
- Historial de reparaciones:
  - Fechas, acciones realizadas, proveedor, costo.
- Control de costos de mantenimiento por equipo y por período.

### 📊 4. Análisis y Reportes

- Dashboard en Streamlit con estadísticas descriptivas:
  - Equipos por ubicación.
  - Equipos por estado.
  - Antigüedad de equipos.
  - Costos de mantenimiento acumulados.
- Gráficos:
  - Barras, líneas, torta (pie charts).
- Exportación de reportes:
  - 📄 PDF
  - 📊 Excel

### 🤖 5. Automatización y Agentes Inteligentes

- Recordatorios automáticos para mantenimientos próximos.
- Alertas de:
  - Equipos obsoletos (por antigüedad).
  - Equipos con alto costo de mantenimiento.
- Notificaciones basadas en reglas de negocio definidas en el backend.

---

## 🗃️ Base de Datos – Supabase (PostgreSQL)

Se utiliza **Supabase** como backend de base de datos en la nube:

- Tablas para:
  - Proveedores
  - Equipos
  - Mantenimientos
  - Historiales y relaciones
- Acceso mediante la **API de Supabase** desde el backend en Python.
- Configuración por variables de entorno.

Ejemplo de `backend/.env` (no subir a GitHub):

SUPABASE_URL=https://TU_PROYECTO.supabase.co
SUPABASE_KEY=TU_SUPABASE_KEY
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000


Ejemplo de `frontend/.env` (no subir a GitHub):

API_BASE_URL=http://backend:8000
SUPABASE_URL=https://TU_PROYECTO.supabase.co
SUPABASE_KEY=TU_SUPABASE_KEY


---

## 🐳 Dockerización y Docker Compose

Cada parte de la aplicación se ejecuta en un contenedor:

- Contenedor para el **backend** (API Gateway + lógica de negocio).
- Contenedor para el **frontend** (Streamlit).
- Orquestación con **Docker Compose**.

`docker-compose.yml`:

version: '3.8'

services:
backend:
build: ./backend
container_name: ti-backend
ports:
- "8000:8000"
env_file:
- ./backend/.env
environment:
- BACKEND_HOST=0.0.0.0
- BACKEND_PORT=8000
networks:
- ti-network
restart: unless-stopped

frontend:
build: ./frontend
container_name: ti-frontend
ports:
- "8501:8501"
env_file:
- ./frontend/.env
depends_on:
- backend
networks:
- ti-network
restart: unless-stopped

networks:
ti-network:
driver: bridge


---

## 🚀 Puesta en Marcha (Local / Nube con Docker)

### 1. Clonar el repositorio

git clone https://github.com/USUARIO/ti-management-app.git
cd ti-management-app


### 2. Configurar variables de entorno

Crear los archivos:

- `backend/.env`
- `frontend/.env`

con las variables necesarias (URLs y keys de Supabase, API_BASE_URL, etc.).

### 3. Construir y levantar los contenedores

docker-compose up --build


Para ejecutar en segundo plano:

docker-compose up -d --build


### 4. Acceso a la aplicación

- Backend (API):  
  http://localhost:8000

- Documentación interactiva (Swagger / OpenAPI):  
  http://localhost:8000/docs

- Frontend (Streamlit):  
  http://localhost:8501

### 5. Detener los servicios

docker-compose down


---

## 📸 Evidencias para el Examen

Se deben presentar las siguientes evidencias:

- Capturas de pantalla de:
  - Dashboard principal.
  - Gestión de proveedores.
  - Gestión de equipos.
  - Gestión de mantenimientos.
  - Módulo de reportes (PDF/Excel).

- Evidencias de base de datos:
  - Tablas creadas en Supabase (estructura).
  - Registros de ejemplo (proveedores, equipos, mantenimientos).

- Evidencias de despliegue:
  - Repositorio en **GitHub** con el código.
  - Contenedores en ejecución (captura de Docker Desktop o logs de `docker-compose`).
  - Despliegue en la nube (si aplica).

---

## 👨‍💻 Mejora y Trabajo Futuro

El sistema puede ampliarse con:

- Autenticación de usuarios y roles (administrador, técnico, auditor).
- Más métricas de análisis y reportes avanzados.
- Integración con otros sistemas de la universidad (RRHH, finanzas, etc.).
- Más agentes inteligentes y canales de notificación (correo, mensajería, etc.).

---

## ✅ Conclusión

Con este proyecto se demuestra la aplicación integrada de:

- Desarrollo web full stack con Python.
- Arquitectura de microservicios.
- Uso de bases de datos en la nube (**Supabase/PostgreSQL**).
- Despliegue profesional con **Docker** y **Docker Compose**.
- Buenas prácticas de ingeniería de software y documentación en **GitHub**.
