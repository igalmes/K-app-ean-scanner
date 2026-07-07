# KIABI - EAN Barcode Scanner & Google Sheets Sync

Este proyecto es una aplicación web y API en Python desarrollada para la unidad de negocio de **KIABI (Grupo One)**. Permite escanear códigos de barras EAN (EAN-13, EAN-8) utilizando la cámara de un celular o computadora (o mediante ingreso manual) y guardarlos en tiempo real en una planilla de **Google Sheets**.

---

## 🚀 Arquitectura del Proyecto

* **Backend:** API REST construida con **FastAPI** (Python 3.8+).
* **Frontend:** Panel interactivo en HTML5, CSS3 vanilla (con glassmorphism y modo oscuro) y Javascript. Integra la cámara con la librería `html5-qrcode`.
* **Seguridad:** Aislamiento total de credenciales mediante variables de entorno (`.env`) y exclusión en Git (`.gitignore`).

---

## 🛠️ Instalación y Configuración Inicial (PC Personal)

Puedes iniciar y probar la aplicación de forma inmediata en tu PC personal gracias al **Modo Demostración** integrado (que guarda los escaneos en memoria local en lugar de fallar si no hay conexión a Google Sheets).

### 1. Clonar o descargar el proyecto
Crea una carpeta en tu computadora y coloca los archivos del proyecto.

### 2. Crear un entorno virtual de Python
Abre la terminal en la carpeta raíz del proyecto y ejecuta:

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows (PowerShell):
.\venv\Scripts\Activate
# En macOS/Linux:
source venv/bin/activate
```

### 3. Instalar dependencias
Instala los paquetes necesarios definidos en `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Iniciar la aplicación
Ejecuta el servidor de desarrollo local:

```bash
uvicorn backend.main:app --reload
```

Abre tu navegador e ingresa a [http://localhost:8000](http://localhost:8000). Verás la interfaz web y podrás escribir códigos manualmente o usar la cámara. Los códigos se guardarán temporalmente en la memoria del servidor de desarrollo.

---

## 📊 Configuración de Google Sheets (Para PC de Trabajo)

Para que los datos se guarden en tu Google Sheet real, debes configurar el enlace siguiendo estos pasos:

### Paso 1: Crear Credenciales de Google Cloud
1. Entra a [Google Cloud Console](https://console.cloud.google.com/).
2. Crea un proyecto nuevo (ej. `Kiabi-EAN-Scanner`).
3. Ve a **API y Servicios** > **Biblioteca**. Busca y activa:
   * **Google Sheets API**
   * **Google Drive API**
4. Ve a **API y Servicios** > **Credenciales**.
5. Haz clic en **Crear Credenciales** > **Cuenta de Servicio (Service Account)**.
6. Dale un nombre y haz clic en **Crear**. No es necesario asignarle roles específicos del proyecto.
7. Una vez creada la cuenta de servicio, haz clic en su dirección de correo electrónico en la lista.
8. Ve a la pestaña **Claves (Keys)** > **Agregar Clave** > **Crear clave nueva**. Elige el formato **JSON** y descárgala.
9. Cambia el nombre del archivo descargado a `credentials.json` y colócalo en la **carpeta raíz** de este proyecto.

### Paso 2: Compartir el Google Sheet
1. Abre tu planilla de Google Sheets de trabajo en el navegador.
2. Haz clic en el botón **Compartir** (esquina superior derecha).
3. Pega el email de la Cuenta de Servicio de Google que creaste (ej. `mi-cuenta@mi-proyecto.iam.gserviceaccount.com`).
4. Otórgale permisos de **Editor** y haz clic en Compartir.

### Paso 3: Configurar el archivo `.env`
1. Copia el archivo `.env.example` y renómbralo como `.env`:
   ```bash
   cp .env.example .env
   ```
2. Abre `.env` con un editor de texto y pega el ID de tu Google Sheet. El ID se encuentra en la URL de la planilla:
   `https://docs.google.com/spreadsheets/d/TU_ID_DE_PLANILLA_AQUI/edit#gid=0`

### Paso 4: Probar la conexión
Corre el script de diagnóstico para verificar que todo esté configurado correctamente:
```bash
python test_sheets.py
```
Si el script muestra un mensaje verde de éxito, ¡tu backend ya está conectado a Google Sheets!

---

## 📱 Cómo Escanear desde el Celular de Trabajo (Red Local)

Para utilizar la cámara de tu celular de trabajo y guardar los datos en tu planilla:

1. Asegúrate de que **tu PC y tu Celular estén conectados a la misma red Wi-Fi**.
2. Averigua la dirección IP local de tu PC. En la terminal de Windows ejecuta:
   ```cmd
   ipconfig
   ```
   Busca la línea que diga `Dirección IPv4` (generalmente algo como `192.168.1.XX` o `10.0.0.XX`).
3. Inicia el servidor de FastAPI permitiendo conexiones externas:
   ```bash
   uvicorn backend.main:app --host 0.0.0.0 --port 8000
   ```
4. Desde el navegador de tu celular de trabajo, accede a: `http://[IP_DE_TU_PC]:8000`.

> [!TIP]
> **Permisos de Cámara en Redes Locales (HTTP):**
> Por seguridad, los navegadores móviles solo permiten usar la cámara en sitios seguros (**HTTPS**) o en `localhost`. Si accedes por IP local (`http://192.168...`) el navegador podría bloquear la cámara.
> * **Solución en Android (Chrome):**
>   1. Entra en tu celular a `chrome://flags/#unsafely-treat-insecure-origin-as-secure`.
>   2. Habilita la opción (Enabled).
>   3. En el cuadro de texto, escribe la IP y puerto de tu servidor: `http://192.168.1.XX:8000` (reemplaza con tu IP).
>   4. Reinicia Chrome. Ahora te permitirá usar la cámara sin problemas.
> * **Alternativa universal:**
>   Puedes usar herramientas como **ngrok** para crear un túnel HTTPS temporal gratuito para desarrollo:
>   `ngrok http 8000`

---

## 🔀 Flujo de Migración a Git Corporativo (Sin Riegos)

El proyecto incluye un archivo `.gitignore` configurado. Esto te asegura que cuando subas el código a Git, **no se subirán tus credenciales de Google ni tu archivo `.env`**.

Para transferir el código a tu PC de trabajo:
1. Sube este repositorio a tu Git corporativo (o pásalo por archivo ZIP).
2. Clónalo/Descárgalo en tu PC de trabajo.
3. El código estará limpio. Sigue los pasos de la sección de **Configuración de Google Sheets** en esa PC, agregando allí el archivo `.env` y el archivo `credentials.json` correspondientes a la cuenta de trabajo.
4. Ejecuta el servidor y la aplicación funcionará de inmediato con los datos corporativos.
