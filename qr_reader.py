"""
QR Code Reader with Real-time Camera
Reads QR codes from a camera stream and sends data to an endpoint via POST
"""

import cv2
import requests
import logging
from pyzbar.pyzbar import decode
from datetime import datetime
import time
import config

# ==================== LOAD CONFIGURATION ====================
ENDPOINT_URL = config.ENDPOINT_URL
REQUEST_TIMEOUT = config.REQUEST_TIMEOUT
DUPLICATE_TIMEOUT = config.DUPLICATE_TIMEOUT
CAMERA_INDEX = config.CAMERA_INDEX
VIDEO_WIDTH = config.VIDEO_WIDTH
VIDEO_HEIGHT = config.VIDEO_HEIGHT
SHOW_RECTANGLES = config.SHOW_RECTANGLES
SHOW_QR_TEXT = config.SHOW_QR_TEXT
RECTANGLE_COLOR = config.RECTANGLE_COLOR
RECTANGLE_THICKNESS = config.RECTANGLE_THICKNESS
CUSTOM_HEADERS = config.CUSTOM_HEADERS
build_request_body = config.build_request_body
# ==================== LOGGING SETUP ====================
handlers = []

if config.LOG_TO_CONSOLE:
    handlers.append(logging.StreamHandler())

handlers.append(logging.FileHandler(config.LOG_FILE))

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL.upper()),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=handlers
)
logger = logging.getLogger(__name__)

# ==================== FUNCTIONS ====================

def send_qr_data(qr_data):
    """
    Send QR data to the endpoint via POST

    Args:
        qr_data: The decoded data from the QR code (string)

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        import json
        import re

        qr_data_clean = qr_data.strip()

        station_id = re.search(r'["\']*station_id["\']*\s*:\s*["\']([^"\']*)["\']', qr_data_clean)
        flight_number = re.search(r'["\']*flight_number["\']*\s*:\s*["\']([^"\']*)["\']', qr_data_clean)
        customer_name = re.search(r'["\']*customer_name["\']*\s*:\s*["\']([^"\']*)["\']', qr_data_clean)
        drawer_id = re.search(r'["\']*drawer_id["\']*\s*:\s*["\']([^"\']*)["\']', qr_data_clean)

        body = {
            "station_id": station_id.group(1) if station_id else "",
            "flight_number": flight_number.group(1) if flight_number else "",
            "customer_name": customer_name.group(1) if customer_name else "",
            "drawer_id": drawer_id.group(1) if drawer_id else ""
        }

        logger.debug(f"Body extraído: {json.dumps(body)}")

        response = requests.post(
            ENDPOINT_URL,
            json=body,
            timeout=REQUEST_TIMEOUT,
            headers={"Content-Type": "application/json", **CUSTOM_HEADERS}
        )

        if response.status_code in [200, 201]:
            logger.info(f"✓ QR sent successfully: {qr_data}")
            return True
        else:
            logger.warning(f"✗ Server returned status {response.status_code}: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        logger.error(f"✗ Connection error: Cannot reach {ENDPOINT_URL}")
        return False
    except requests.exceptions.Timeout:
        logger.error(f"✗ Timeout: Request took longer than {REQUEST_TIMEOUT}s")
        return False
    except Exception as e:
        logger.error(f"✗ Error sending data: {str(e)}")
        return False


def read_qr_codes_from_camera():
    """
    Main function to read QR codes from camera in real-time
    """
    # Initialize camera
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        logger.error("✗ Cannot open camera. Make sure a camera is connected.")
        return

    logger.info("✓ Camera opened successfully")
    logger.info(f"Sending QR data to: {ENDPOINT_URL}")
    logger.info("Press 'q' to quit")

    last_qr_data = None
    last_qr_time = 0

    try:
        while True:
            ret, frame = camera.read()

            if not ret:
                logger.error("✗ Failed to read frame from camera")
                break

            decoded_objects = decode(frame)

            for obj in decoded_objects:
                qr_data = obj.data.decode('utf-8')

                current_time = time.time()
                if qr_data != last_qr_data or (current_time - last_qr_time) > DUPLICATE_TIMEOUT:
                    logger.info(f"→ QR detected: {qr_data}")

                    if send_qr_data(qr_data):
                        last_qr_data = qr_data
                        last_qr_time = current_time

                (x, y, w, h) = obj.rect
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

                cv2.putText(frame, qr_data, (x, y - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            status = "QR SCANNING" if not decoded_objects else f"QR DETECTED: {len(decoded_objects)}"
            cv2.putText(frame, status, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, "Press 'q' to quit", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            cv2.imshow('QR Code Reader', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                logger.info("✓ Exiting QR reader")
                break

    except KeyboardInterrupt:
        logger.info("✓ Interrupted by user")
    except Exception as e:
        logger.error(f"✗ Unexpected error: {str(e)}")
    finally:
        camera.release()
        cv2.destroyAllWindows()
        logger.info("✓ Camera released and windows closed")


# ==================== MAIN ====================
if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("QR CODE READER - Real-time Camera Scanner")
    logger.info("=" * 50)
    read_qr_codes_from_camera()
