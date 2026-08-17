import time
import ctypes
from ctypes import wintypes

import pygame
import pyautogui


# ============================================================
# SAP XBOX CONTROLLER - V2
#
# A       = ENTER
# B       = ESC
# X       = F3
# Y       = F8
# LB      = TAB
# RB      = SHIFT+TAB
# BACK    = SAP LOCK toggle
# START   = SAP LOCK toggle
# DPAD    = Flechas
#
# SAP LOCK permite usar el joystick aunque la consola
# de Python no tenga el foco.
# ============================================================


# ------------------------------------------------------------
# Windows API
# ------------------------------------------------------------

user32 = ctypes.windll.user32

EnumWindowsProc = ctypes.WINFUNCTYPE(
    wintypes.BOOL,
    wintypes.HWND,
    wintypes.LPARAM
)


# ------------------------------------------------------------
# Variables
# ------------------------------------------------------------

sap_lock = False
sap_window = None

button_state = {}

last_hat = (0, 0)

last_lock_button = 0

LOCK_BUTTON_BACK = 6
LOCK_BUTTON_START = 7


# ------------------------------------------------------------
# Inicializar joystick
# ------------------------------------------------------------

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:

    print("==========================================")
    print(" ERROR")
    print(" No se detecto ningun joystick Xbox.")
    print("==========================================")

    input("ENTER para salir...")
    raise SystemExit


joystick = pygame.joystick.Joystick(0)
joystick.init()


# ------------------------------------------------------------
# Buscar ventana SAP
# ------------------------------------------------------------

def find_sap_window():

    result = []

    def callback(hwnd, lParam):

        if not user32.IsWindowVisible(hwnd):
            return True

        length = user32.GetWindowTextLengthW(hwnd)

        if length == 0:
            return True

        buffer = ctypes.create_unicode_buffer(length + 1)

        user32.GetWindowTextW(
            hwnd,
            buffer,
            length + 1
        )

        title = buffer.value

        title_lower = title.lower()

        # ----------------------------------------------------
        # Detección por título
        # ----------------------------------------------------

        if (
            "sap easy access" in title_lower
            or "sap gui" in title_lower
            or title_lower.startswith("sap:")
            or " - sap" in title_lower
        ):

            result.append(hwnd)
            return False

        return True

    user32.EnumWindows(
        EnumWindowsProc(callback),
        0
    )

    if result:
        return result[0]

    return None


# ------------------------------------------------------------
# Obtener título de ventana
# ------------------------------------------------------------

def get_window_title(hwnd):

    if not hwnd:
        return ""

    length = user32.GetWindowTextLengthW(hwnd)

    if length == 0:
        return ""

    buffer = ctypes.create_unicode_buffer(length + 1)

    user32.GetWindowTextW(
        hwnd,
        buffer,
        length + 1
    )

    return buffer.value


# ------------------------------------------------------------
# Actualizar SAP
# ------------------------------------------------------------

def update_sap_window():

    global sap_window

    sap_window = find_sap_window()

    if sap_window:

        title = get_window_title(sap_window)

        print()
        print("[SAP] Ventana detectada:")
        print("      " + title)

    else:

        print()
        print("[SAP] No se encontro una ventana SAP GUI.")


# ------------------------------------------------------------
# SAP LOCK
# ------------------------------------------------------------

def toggle_sap_lock():

    global sap_lock

    if not sap_window:

        update_sap_window()

    if not sap_window:

        print()
        print("[LOCK] No se puede activar.")
        print("[LOCK] SAP GUI no fue detectado.")
        return

    sap_lock = not sap_lock

    print()

    if sap_lock:

        print("==========================================")
        print(" SAP LOCK: ACTIVADO")
        print("==========================================")
        print("El joystick ahora controla SAP.")

    else:

        print("==========================================")
        print(" SAP LOCK: DESACTIVADO")
        print("==========================================")


# ------------------------------------------------------------
# Mandar tecla a SAP
# ------------------------------------------------------------

def send_key(key):

    if not sap_window:

        update_sap_window()

    if not sap_window:

        print("[ERROR] SAP no encontrado.")
        return

    if not sap_lock:

        print(f"[IGNORADO] SAP LOCK OFF -> {key}")
        return

    print(f"[SAP] {key}")

    # --------------------------------------------------------
    # Llevar SAP al frente
    # --------------------------------------------------------

    try:

        user32.SetForegroundWindow(sap_window)

    except Exception:
        pass

    # --------------------------------------------------------
    # Mandar tecla
    # --------------------------------------------------------

    pyautogui.press(key)


# ------------------------------------------------------------
# Mandar combinación
# ------------------------------------------------------------

def send_hotkey(*keys):

    if not sap_window:

        update_sap_window()

    if not sap_window:

        return

    if not sap_lock:

        print("[IGNORADO] SAP LOCK OFF")

        return

    print("[SAP] " + "+".join(keys))

    try:

        user32.SetForegroundWindow(sap_window)

    except Exception:
        pass

    pyautogui.hotkey(*keys)


# ------------------------------------------------------------
# Botones
# ------------------------------------------------------------

def handle_button(button, pressed):

    global button_state

    previous = button_state.get(button, False)

    button_state[button] = pressed

    # Solo actuar al presionar
    if pressed and not previous:

        # ----------------------------------------------------
        # A
        # ----------------------------------------------------

        if button == 0:

            send_key("enter")


        # ----------------------------------------------------
        # B
        # ----------------------------------------------------

        elif button == 1:

            send_key("esc")


        # ----------------------------------------------------
        # X
        # ----------------------------------------------------

        elif button == 2:

            send_key("f3")


        # ----------------------------------------------------
        # Y
        # ----------------------------------------------------

        elif button == 3:

            send_key("f8")


        # ----------------------------------------------------
        # LB
        # ----------------------------------------------------

        elif button == 4:

            send_key("tab")


        # ----------------------------------------------------
        # RB
        # ----------------------------------------------------

        elif button == 5:

            send_hotkey(
                "shift",
                "tab"
            )


        # ----------------------------------------------------
        # BACK
        # ----------------------------------------------------

        elif button == LOCK_BUTTON_BACK:

            toggle_sap_lock()


        # ----------------------------------------------------
        # START
        # ----------------------------------------------------

        elif button == LOCK_BUTTON_START:

            toggle_sap_lock()


# ------------------------------------------------------------
# D-PAD
# ------------------------------------------------------------

def handle_hat(value):

    x, y = value

    # Arriba

    if y == 1:

        send_key("up")


    # Abajo

    elif y == -1:

        send_key("down")


    # Izquierda

    if x == -1:

        send_key("left")


    # Derecha

    elif x == 1:

        send_key("right")


# ------------------------------------------------------------
# Estado
# ------------------------------------------------------------

def print_status():

    print()
    print("------------------------------------------")

    if sap_lock:

        print(" STATUS: SAP LOCK ON")

    else:

        print(" STATUS: SAP LOCK OFF")

    if sap_window:

        print(
            " SAP:    "
            + get_window_title(sap_window)
        )

    else:

        print(" SAP:    NO DETECTADO")

    print("------------------------------------------")


# ------------------------------------------------------------
# Inicio
# ------------------------------------------------------------

print()
print("==========================================")
print("        SAP XBOX CONTROLLER V2")
print("==========================================")

print()
print("Joystick:")
print("  " + joystick.get_name())

print()
print("MAPEO")
print("------------------------------------------")
print(" A       -> ENTER")
print(" B       -> ESC")
print(" X       -> F3")
print(" Y       -> F8")
print(" LB      -> TAB")
print(" RB      -> SHIFT + TAB")
print(" D-PAD   -> Flechas")
print()
print(" BACK    -> SAP LOCK ON/OFF")
print(" START   -> SAP LOCK ON/OFF")
print()
print("CTRL+C para salir.")
print("------------------------------------------")


# Buscar SAP al iniciar

update_sap_window()

print_status()


# ------------------------------------------------------------
# LOOP PRINCIPAL
# ------------------------------------------------------------

try:

    while True:

        pygame.event.pump()


        # ----------------------------------------------------
        # Botones
        # ----------------------------------------------------

        for button in range(
            joystick.get_numbuttons()
        ):

            pressed = joystick.get_button(button)

            handle_button(
                button,
                pressed
            )


        # ----------------------------------------------------
        # D-PAD
        # ----------------------------------------------------

        if joystick.get_numhats() > 0:

            hat = joystick.get_hat(0)

            if hat != last_hat:

                handle_hat(hat)

                last_hat = hat


        # ----------------------------------------------------
        # Si SAP desapareció, buscarlo nuevamente
        # ----------------------------------------------------

        if sap_window:

            if not user32.IsWindow(sap_window):

                print()
                print("[SAP] Ventana cerrada.")

                sap_window = None

                sap_lock = False

        else:

            # Buscar cada ~2 segundos

            if int(time.time() * 2) % 4 == 0:

                update_sap_window()


        time.sleep(0.02)


except KeyboardInterrupt:

    print()
    print("Saliendo...")


finally:

    joystick.quit()
    pygame.quit()
