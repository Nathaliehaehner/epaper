import sys
import os
from PIL import Image

try:
    from waveshare_epd import epd2in13_V4
    RASPI = True
except ImportError as e:
    RASPI = False
    print(f"Waveshare-Bibliothek nicht gefunden: {e}")


def load_and_resize(image_path, width, height):
    """Bild laden und auf Display-Größe anpassen (Seitenverhältnis beibehalten)."""
    img = Image.open(image_path)
    img.thumbnail((width, height))
    # Zentriert auf schwarzem Hintergrund platzieren
    canvas = Image.new("RGB", (width, height), (255, 255, 255))
    x = (width - img.width) // 2
    y = (height - img.height) // 2
    canvas.paste(img, (x, y))
    return canvas


def show_on_epaper(image_path):
    """Bild auf dem Waveshare 2.13" V4 E-Paper anzeigen."""
    epd = epd2in13_V4.EPD()
    try:
        epd.init()
        epd.Clear(0xFF)

        # Display-Auflösung: 122 x 250
        img = load_and_resize(image_path, epd.height, epd.width)
        img = img.rotate(180)  # Display-Orientierung anpassen falls nötig

        epd.display(epd.getbuffer(img))
        epd.sleep()
        print(f"Bild '{image_path}' wird auf dem E-Paper angezeigt.")
    except Exception as e:
        print(f"Fehler beim Anzeigen: {e}")
        epd.sleep()


def show_preview(image_path):
    """Lokale Vorschau speichern (wenn kein Raspi vorhanden)."""
    # Gleiche Auflösung wie das 2.13" V4 Display simulieren
    img = load_and_resize(image_path, 250, 122)
    preview_path = "preview.png"
    img.save(preview_path)
    print(f"Vorschau gespeichert als '{preview_path}' (kein Raspi erkannt)")


def main():
    if len(sys.argv) < 2:
        # Standard-Bild verwenden falls kein Argument
        default = os.path.join("images", "hooray.png")
        if os.path.exists(default):
            image_path = default
        else:
            print("Verwendung: python show_images.py <bild-pfad>")
            print("Beispiel:   python show_images.py images/hooray.png")
            sys.exit(1)
    else:
        image_path = sys.argv[1]

    if not os.path.exists(image_path):
        print(f"Fehler: Datei '{image_path}' nicht gefunden.")
        sys.exit(1)

    if RASPI:
        show_on_epaper(image_path)
    else:
        show_preview(image_path)


if __name__ == "__main__":
    main()