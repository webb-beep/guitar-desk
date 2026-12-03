# Guitar Desk

A Windows x64 guitar monitor with clean, acoustic, rhythm and metal presets. Pick your line input and headphones to start monitoring.

## Install

Download and run [GuitarDeskSetup.exe](https://github.com/webb-beep/guitar-desk/releases/download/installer/GuitarDeskSetup.exe). Setup downloads the current app from this repository, prepares Python and installs the audio components for your Windows account. The first installation needs an internet connection. Launch **Guitar Desk** from Start.

Click **Check for updates** to install changes published on the `main` branch. Keep playing while the update downloads. After a successful update, close Guitar Desk and open it again from Start. Your saved tones and routing preferences stay in your per-user settings folder.

## First session

Connect the amp’s headphone output to the computer’s line input. Start with the amp volume low. In Guitar Desk, select the physical guitar input and the headphones you want to use, then start monitoring. **Amp direct** lets you hear the incoming signal. Switch it off to play through a preset.

## Find a tone

Choose **Guitar** or **Bass** at the top of the tone library. Guitar opens by default, and the app remembers your instrument when you close it. Browse by family or type a sound such as “slap”, “fingerstyle” or “warm” in **Find a tone**. Each instrument keeps its own saved tones and last settings. Master volume carries across when you switch.

Open **Guitar → String instruments** for banjo, mandolin and 12-string sounds. The **Strings** tab adjusts the octave voice, paired strings, banjo-head resonance and how quickly notes decay.

## If setup stops

Download a fresh copy of the installer from the link above. If it reports an audio component setup error, open `%LOCALAPPDATA%\GuitarDesk\setup-output.log` and share the error at the end. If Windows stops the installer before the wizard opens, the exact Windows message helps distinguish that from a download or component error.

## Build the installer

On Windows x64 with Inno Setup 6.5 or newer, run `packaging\build.ps1`. The result is `dist\GuitarDeskSetup.exe`. The same installer fetches future revisions from GitHub.
