Overview

Vista Environment 1.0 is a macOS desktop transformation layer built with PyQt6 that recreates the visual style and core interface behavior of Microsoft Windows Vista.

It implements Aero Glass transparency, Flip3D window switching, an always-on-top taskbar, a Start Menu, and authentic Windows Vista system assets — all running natively on macOS as a user-space environment.

Built With

Python

PyQt6

hammerspoon (custom window buttons)

macOS system tray integration

Packaged using Py2App

Features

Aero Glass transparency effects

Flip3D app switcher with dedicated taskbar activation button

Always-on-top Windows Vista–style taskbar

Start Menu with integrated system tray

Customizable taskbar positioning

macOS menu bar system tray icon

Authentic Windows Vista icons sourced from a real installation

Windows Vista startup sound (plays when the taskbar initializes)

Complete visual transformation environment

Known Issues

Changes made in the Settings app (such as taskbar positioning or layout adjustments) require a full restart of Vista Environment to apply.

Flip3D animation performance may vary depending on system load and number of open windows.

The always-on-top taskbar may overlap fullscreen or modal applications in certain situations.

The macOS menu bar system tray icon may not always fully sync after rapid restarts.

The startup sound plays when the taskbar starts, not when macOS boots.
The Flip3D feature in the taskbar can only be used once per session.

Details:

The first time you click the Flip3D button after booting your system (or starting the taskbar manually), the function works as expected.

If you try to use Flip3D a second time during the same session, the taskbar may crash.

To use Flip3D again, you must restart the taskbar.

Workaround:

Ensure the taskbar is running in your startup folder so it launches automatically after reboot.

After reboot, Flip3D will be available for one use per session.

Status:

This is a known limitation of the current Flip3D implementation and will be addressed in future updates.






Compatibility

macOS

Built with PyQt6

Packaged as a macOS application bundle

Disclaimer

This project is a visual recreation created for educational and nostalgic purposes. Windows Vista assets remain the property of Microsoft.
