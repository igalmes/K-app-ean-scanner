import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_connection():
    print("=" * 60)
    print("  K-APP EAN SCANNER - GOOGLE SHEETS CONNECTION TEST  ")
    print("=" * 60)
    
    credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
    sheet_id = os.getenv("GOOGLE_SHEET_ID")
    sheet_name = os.getenv("GOOGLE_SHEET_NAME", "Sheet1")
    
    # 1. Check env file and config
    if not os.path.exists(".env"):
        print("[!] ERROR: No se encontró el archivo '.env'.")
        print("    Por favor, copia '.env.example' como '.env' y configúralo con el ID de tu planilla.")
        return False
        
    print(f"[*] Configuración cargada:")
    print(f"    - Archivo de credenciales: {credentials_path}")
    print(f"    - ID de Google Sheet: {sheet_id}")
    print(f"    - Nombre de la pestaña: {sheet_name}")
    print("-" * 60)

    # 2. Check credentials file
    if not os.path.exists(credentials_path):
        print(f"[!] ERROR: No se encontró el archivo de credenciales en '{credentials_path}'.")
        print("    Descarga la clave JSON de tu Service Account de Google Cloud y colócala en este directorio.")
        return False
    
    try:
        import gspread
        from google.oauth2.service_account import Credentials
    except ImportError:
        print("[!] ERROR: Faltan instalar librerías. Por favor ejecuta:")
        print("    pip install -r requirements.txt")
        return False

    # 3. Authenticate and connect
    print("[*] Conectando con Google APIs...")
    try:
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = Credentials.from_service_account_file(credentials_path, scopes=scopes)
        client = gspread.authorize(creds)
        
        # Display Service Account Email to make sharing easier
        service_account_email = creds.service_account_email
        print(f"[*] Autenticado correctamente como Service Account:")
        print(f"    👉 Email: {service_account_email}")
        print("    (Asegúrate de que este email esté agregado como EDITOR en tu Google Sheet)")
        print("-" * 60)
        
    except Exception as e:
        print(f"[!] ERROR de Autenticación: {e}")
        print("    El archivo JSON de credenciales podría estar dañado o ser inválido.")
        return False

    # 4. Open spreadsheet
    if not sheet_id:
        print("[!] ERROR: GOOGLE_SHEET_ID no está configurado en el archivo '.env'.")
        return False

    print(f"[*] Intentando abrir el Google Sheet con ID '{sheet_id}'...")
    try:
        spreadsheet = client.open_by_key(sheet_id)
        print(f"[*] Planilla abierta con éxito: '{spreadsheet.title}'")
    except gspread.exceptions.SpreadsheetNotFound:
        print("[!] ERROR: No se encontró el Google Sheet.")
        print("    Verifica que el ID en el archivo '.env' sea exactamente el correcto.")
        return False
    except gspread.exceptions.APIError as e:
        print(f"[!] ERROR de Permisos de API: {e}")
        print("    Esto usualmente significa que no has compartido tu Google Sheet con el Service Account.")
        print(f"    Por favor, abre tu Google Sheet en el navegador, ve a 'Compartir' y agrega el email:")
        print(f"    👉 {service_account_email}")
        print("    como EDITOR. Luego vuelve a correr este test.")
        return False
    except Exception as e:
        print(f"[!] ERROR inesperado al abrir la planilla: {e}")
        return False

    # 5. Open sheet tab
    try:
        try:
            sheet = spreadsheet.worksheet(sheet_name)
            print(f"[*] Pestaña '{sheet_name}' encontrada.")
        except gspread.exceptions.WorksheetNotFound:
            print(f"[*] Pestaña '{sheet_name}' no encontrada. Creándola...")
            sheet = spreadsheet.add_worksheet(title=sheet_name, rows="1000", cols="3")
            sheet.append_row(["Timestamp", "EAN Code", "Device/Source"])
            print(f"[+] Pestaña '{sheet_name}' creada con éxito y encabezados agregados.")

        # 6. Attempt a test write row
        print("[*] Intentando escribir fila de prueba...")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        test_ean = "999999999999"
        test_source = "Test de Conexión (Terminal)"
        
        sheet.append_row([timestamp, test_ean, test_source])
        print(f"[+] ¡Éxito! Se ha guardado el código '{test_ean}' en la planilla.")
        print("=" * 60)
        print("  🎉 ¡CONEXIÓN VERIFICADA Y FUNCIONANDO CORRECTAMENTE! 🎉  ")
        print("  Ya puedes iniciar la aplicación ejecutando:")
        print("  uvicorn backend.main:app --reload")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"[!] ERROR al escribir en la planilla: {e}")
        return False

if __name__ == "__main__":
    test_connection()
