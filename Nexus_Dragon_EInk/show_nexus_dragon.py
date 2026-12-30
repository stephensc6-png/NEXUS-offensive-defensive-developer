#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.append(
    "/home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib"
)

from PIL import Image
from waveshare_epd import epd2in13_V4

IMAGE_PATH = Path("/home/nexusadmin/nexus_dragon.bmp")

epd = epd2in13_V4.EPD()

try:
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(f"Missing image: {IMAGE_PATH}")

    # Waveshare 2.13-inch V4 framebuffer is 250 x 122 in this example orientation.
    image = Image.open(IMAGE_PATH).convert("1")
    if image.size != (epd.height, epd.width):
        image = image.resize((epd.height, epd.width))

    epd.init()
    epd.display(epd.getbuffer(image))
    print("Nexus dragon icon displayed.")
    epd.sleep()

except KeyboardInterrupt:
    print("Stopped.")
finally:
    epd2in13_V4.epdconfig.module_exit(cleanup=True)
