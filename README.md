[Uploading README.md…]()
# Volume Manager

A small Windows app that sets the volume of each program separately, one click from the system tray.

## How to use

1. Start the app. A blue icon with three bars appears next to the clock (it may be hidden under the **^** arrow).
2. Click the icon to open the window.
3. Move a slider to change that app's volume, or tick **Mute**.
4. Closing the window only hides it. To exit, right-click the icon and choose **Quit**.

Only programs that are using sound appear in the list. An app cannot be louder than the system volume.

## Install

Download `VolumeManager-Setup.exe` from **Releases**, run it, then search for **Volume Manager** in the Start menu.

## Build from source

```
python -m pip install pycaw pystray pillow pyinstaller
python -m PyInstaller --onefile --noconsole --name VolumeManager --icon=icon.ico --hidden-import pystray._win32 volume_manager.py
```

Then open `VolumeManager.iss` in Inno Setup and press F9.

## Libraries

pycaw (MIT), comtypes (MIT), pystray (LGPL), Pillow (MIT-CMU)

## Credits

Made by **Ali Azizi** with help from Claude (Anthropic).
