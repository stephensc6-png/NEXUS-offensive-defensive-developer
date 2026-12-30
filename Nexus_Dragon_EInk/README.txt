Nexus OS Dragon E-Ink image
===========================

Files:
- nexus_dragon.bmp: 250 x 122 monochrome dithered image.
- show_nexus_dragon.py: displays the BMP using the Waveshare 2.13-inch V4 driver.

Copy both files from your Windows computer to the Pi (PowerShell):
scp "$HOME\Downloads\nexus_dragon.bmp" nexusadmin@nexus.local:~
scp "$HOME\Downloads\show_nexus_dragon.py" nexusadmin@nexus.local:~

If the files are in a different folder, change the local paths accordingly.

On the Pi, run:
sudo python3 ~/show_nexus_dragon.py

This displays the image once. The display retains the image after the script exits.
The script assumes the Waveshare repository is at:
 /home/nexusadmin/e-Paper/RaspberryPi_JetsonNano/python/lib
