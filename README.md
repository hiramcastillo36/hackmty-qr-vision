# QR Code Reader - Real-time Camera Scanner

Una aplicación Python que lee códigos QR en tiempo real desde una cámara y envía los datos a un endpoint mediante POST.

## Requisitos

- Python 3.7+
- Cámara conectada a tu computadora
- Las dependencias listadas en `requirements.txt`

## Instalación

1. **Clona o descarga el proyecto:**
```bash
cd /Users/hiramcastillo/Documents/qr-lector-hackmty
```

2. **Instala las dependencias:**
```bash
pip install -r requirements.txt
```

## Configuración

### Endpoint URL
Edita el archivo `qr_reader.py` y modifica la variable `ENDPOINT_URL`:

```python
ENDPOINT_URL = "http://tu-servidor.com/api/qr"  # Tu endpoint aquí
```

### Estructura del JSON
Por defecto, el script envía un JSON con esta estructura:
```json
{
  "qr_data": "contenido del QR",
  "timestamp": "2024-10-25T22:00:00.123456",
  "source": "camera"
}
```

Si tu endpoint requiere una estructura diferente, modifica la función `build_request_body()` en `qr_reader.py`:

```python
def build_request_body(qr_data):
    return {
        # Personaliza según tus necesidades
        "data": qr_data,
        "timestamp": datetime.now().isoformat()
    }
```

### Headers y Autenticación
Si necesitas agregar headers adicionales o autenticación, modifica la función `send_qr_data()`:

```python
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer tu-token-aqui"
}

response = requests.post(
    ENDPOINT_URL,
    json=body,
    timeout=REQUEST_TIMEOUT,
    headers=headers
)
```

## Uso

Ejecuta el script:
```bash
python qr_reader.py
```

### Controles
- **Q**: Presiona la tecla 'q' para salir
- **Ctrl+C**: Interrumpir la ejecución

## Características

✓ Lee códigos QR en tiempo real desde la cámara
✓ Envía datos mediante POST a tu endpoint
✓ Evita enviar duplicados consecutivamente
✓ Muestra feedback visual en pantalla
✓ Logging de eventos en archivo y consola
✓ Manejo robusto de errores
✓ Detección automática de reconexión

## Logs

Los eventos se registran en:
- **Archivo**: `qr_reader.log`
- **Consola**: Salida en tiempo real

## Solución de Problemas

### "Cannot open camera"
- Asegúrate de que la cámara está conectada
- Verifica permisos de acceso a la cámara en macOS/Linux
- Intenta cambiar el número de cámara en el código (0, 1, 2, etc.)

### "Connection refused"
- Verifica que el endpoint está en línea
- Comprueba la URL del endpoint
- Revisa los logs para más detalles

### "No module named 'pyzbar'"
- Ejecuta: `pip install -r requirements.txt`
- En algunos sistemas puede requerir dependencias adicionales: `brew install zbar` (macOS)

## Dependencias

- **opencv-python**: Captura de video desde cámara
- **pyzbar**: Decodificación de códigos QR
- **requests**: Peticiones HTTP POST

## Licencia

Libre para uso educativo y comercial.
# hackmty-qr-vision
