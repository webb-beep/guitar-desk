# Guitar Desk

A Windows x64 guitar monitor with clean, acoustic, rhythm and metal presets. Pick your line input and headphones to start monitoring. Optional Discord send uses an existing Wave Link setup.

## Install

Download and run [GuitarDeskSetup.exe](https://github.com/webb-beep/guitar-desk/releases/download/installer/GuitarDeskSetup.exe). Setup downloads the current app from this repository, prepares Python and installs the audio components for your Windows account. The first installation needs an internet connection. Launch **Guitar Desk** from Start.

Click **Check for updates** to install changes published on the `main` branch. Keep playing while the update downloads. After a successful update, close Guitar Desk and open it again from Start. Your saved tones and routing preferences stay in your per-user settings folder.

## Build the installer

On Windows x64 with Inno Setup 6.5 or newer, run `packaging\build.ps1`. The result is `dist\GuitarDeskSetup.exe`. The same installer fetches future revisions from GitHub.
