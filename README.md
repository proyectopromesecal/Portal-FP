# Mapa de Farmacias 💊

Una aplicación web moderna para visualizar y gestionar farmacias en un mapa interactivo.

![Pharmacy Map](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-199900?style=for-the-badge&logo=leaflet&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=for-the-badge&logo=microsoft-sql-server&logoColor=white)

## 🌟 Características

- **Mapa Interactivo**: Visualización de farmacias con marcadores coloridos en OpenStreetMap
- **API REST**: Backend completo con FastAPI para gestionar farmacias
- **Diseño Moderno**: Interfaz premium con efectos glassmorphism y animaciones suaves
- **CRUD Completo**: Crear, leer, actualizar y eliminar farmacias
- **Responsive**: Diseño adaptable a diferentes tamaños de pantalla

## 🏗️ Arquitectura

```
Mapa-Farmacias/
├── backend/
│   ├── __init__.py
│   ├── main.py          # Aplicación FastAPI principal
│   ├── database.py      # Configuración de base de datos
│   ├── models.py        # Modelos SQLAlchemy
│   ├── schemas.py       # Esquemas Pydantic
│   └── routes.py        # Endpoints de la API
├── frontend/
│   ├── index.html       # Página principal
│   ├── style.css        # Estilos CSS
│   └── app.js           # Lógica JavaScript + Leaflet
├── database/
│   └── schema.sql       # Esquema de base de datos
├── .env.example         # Plantilla de variables de entorno
└── requirements.txt     # Dependencias Python
```

## 🚀 Instalación en Ubuntu/Linux

### 1. Requisitos Previos

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python 3 y pip
sudo apt install python3 python3-pip python3-venv -y

# Instalar dependencias del sistema
sudo apt install unixodbc unixodbc-dev -y
```

### 2. Instalar Microsoft ODBC Driver para SQL Server

```bash
# Agregar repositorio de Microsoft
curl https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
curl https://packages.microsoft.com/config/ubuntu/$(lsb_release -rs)/prod.list | sudo tee /etc/apt/sources.list.d/mssql-release.list

# Actualizar e instalar driver
sudo apt update
sudo ACCEPT_EULA=Y apt install msodbcsql17 -y

# Verificar instalación
odbcinst -q -d
```

### 3. Configurar el Proyecto

```bash
# Clonar o navegar al directorio del proyecto
cd /path/to/Mapa-Farmacias

# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 4. Configurar Variables de Entorno

```bash
# Copiar plantilla de configuración
cp .env.example .env

# Editar configuración
nano .env
```

Configurar las siguientes variables:

```env
DB_SERVER=tu-servidor-sql.com
DB_NAME=FarmaciasDB
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña_segura
DB_DRIVER=ODBC Driver 17 for SQL Server
```

### 5. Configurar Base de Datos

Ejecutar el script SQL en SQL Server:

```bash
# Conectar a SQL Server y ejecutar schema.sql
sqlcmd -S tu-servidor -U tu_usuario -P tu_contraseña -i database/schema.sql
```

O usar SQL Server Management Studio (SSMS) para ejecutar `database/schema.sql`.

### 6. Ejecutar la Aplicación

```bash
# Asegurarse de estar en el directorio del proyecto
cd /path/to/Mapa-Farmacias

# Activar entorno virtual (si no está activado)
source venv/bin/activate

# Ejecutar servidor FastAPI
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

La aplicación estará disponible en:
- **Frontend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **API ReDoc**: http://localhost:8000/redoc

## 📡 API Endpoints

### Listar Farmacias
```http
GET /api/farmacias
```

### Obtener Farmacia por ID
```http
GET /api/farmacias/{id}
```

### Crear Farmacia
```http
POST /api/farmacias
Content-Type: application/json

{
  "nombre": "Farmacia Ejemplo",
  "direccion": "Calle Principal 123",
  "latitud": -33.4489,
  "longitud": -70.6693
}
```

### Actualizar Farmacia
```http
PUT /api/farmacias/{id}
Content-Type: application/json

{
  "nombre": "Farmacia Actualizada",
  "direccion": "Nueva Dirección 456",
  "latitud": -33.4500,
  "longitud": -70.6700
}
```

### Eliminar Farmacia
```http
DELETE /api/farmacias/{id}
```

## 🎨 Uso de la Aplicación

1. **Ver Farmacias**: Al abrir la aplicación, verás todas las farmacias en el mapa con marcadores coloridos
2. **Agregar Farmacia**: 
   - Completa el formulario en el panel lateral
   - O haz clic en el mapa para obtener las coordenadas automáticamente
3. **Ver Detalles**: Haz clic en cualquier marcador para ver información de la farmacia
4. **Navegar**: Usa la lista del panel lateral para centrar el mapa en una farmacia específica

## 🔧 Configuración Adicional

### Ejecutar en Producción

```bash
# Instalar gunicorn
pip install gunicorn

# Ejecutar con gunicorn
gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Configurar como Servicio Systemd

Crear archivo `/etc/systemd/system/farmacias.service`:

```ini
[Unit]
Description=Farmacias Map API
After=network.target

[Service]
User=tu_usuario
WorkingDirectory=/path/to/Mapa-Farmacias
Environment="PATH=/path/to/Mapa-Farmacias/venv/bin"
ExecStart=/path/to/Mapa-Farmacias/venv/bin/gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

Activar servicio:

```bash
sudo systemctl daemon-reload
sudo systemctl enable farmacias
sudo systemctl start farmacias
sudo systemctl status farmacias
```

## 🐛 Solución de Problemas

### Error de Conexión a SQL Server

- Verificar que SQL Server esté accesible desde Ubuntu
- Comprobar firewall y puertos (default: 1433)
- Verificar credenciales en `.env`

### Error con ODBC Driver

```bash
# Verificar drivers instalados
odbcinst -q -d

# Si no aparece "ODBC Driver 17 for SQL Server", reinstalar
sudo ACCEPT_EULA=Y apt install msodbcsql17 -y
```

### Error de Importación de Módulos

```bash
# Asegurarse de que el entorno virtual esté activado
source venv/bin/activate

# Reinstalar dependencias
pip install -r requirements.txt
```

## 📝 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👨‍💻 Desarrollo

Para contribuir al proyecto:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Contacto

Para preguntas o soporte, por favor abre un issue en el repositorio.

---

Hecho con ❤️ usando FastAPI, Leaflet.js y SQL Server
