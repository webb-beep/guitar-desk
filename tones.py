# Name, minimum, maximum, initial value, unit, hover help.
GROUPS = {
    "Amp": [
        ("Input gain", -24, 24, 0, "dB", "Sets the guitar level entering the effects. Clipping at Line In must be reduced at the source."),
        ("Drive", 0, 36, 0, "dB", "Adds overdrive to the guitar. At zero the drive stage is bypassed."),
        ("Body", 0, 100, 0, "%", "Blends in acoustic-style body voicing. Increase it for resonant chords and a brighter string sound."),
        ("Bass", -15, 15, 0, "dB", "Boosts or cuts low frequencies around 160 Hz. Reduce for a tighter low end."),
        ("Middle", -15, 15, 0, "dB", "Shapes the body of the note around 800 Hz. A small boost helps a clean lead stand out."),
        ("Treble", -15, 15, 0, "dB", "Shapes brightness above about 3.2 kHz. Turn down if the pick attack sounds sharp."),
        ("Master", -48, 0, -12, "dB", "Sets headphone playback level after all effects. Start low when changing tones.")],
    "Voicing": [
        ("Soundboard", 0, 100, 0, "%", "Adds resonances shaped like an acoustic guitar top. Turn up for a more woody response to a pluck."),
        ("Body size", 0, 100, 50, "%", "Shifts the soundboard resonances. Smaller values favor higher resonances; larger ones bring out the lower body tones."),
        ("Tightness", 0, 100, 0, "%", "Trims bass going into the drive stage. Increase it for more defined palm mutes with high gain."),
        ("Cabinet", 0, 100, 0, "%", "Shapes the speaker sound of a driven tone. Adjust it to change the low-mid weight and high-frequency bite."),
        ("Chorus", 0, 100, 0, "%", "Blends a slowly modulated copy with the original guitar. Try a little for shimmering clean chords.")],
    "Dynamics": [
        ("Threshold", -60, 0, -22, "dB", "Notes above this level start to be turned down. Lower it to compress more of the note. Quiet notes can pass below it."),
        ("Ratio", 1, 12, 1, ":1", "At 2:1, a steady note 6 dB over threshold comes out about 3 dB over. At 1:1 the compressor is bypassed."),
        ("Attack", 1, 100, 12, "ms", "Sets how quickly the compressor reacts. A longer attack lets more of the pick through."),
        ("Release", 20, 500, 120, "ms", "Sets how quickly compression eases after a loud note. Longer settings smooth the return.")],
    "Space": [
        ("Delay mix", 0, 60, 0, "%", "Blends in echoes. At zero you hear the direct note without an echo."),
        ("Delay time", 20, 900, 320, "ms", "Spaces out the echo repeats. This is separate from monitoring latency."),
        ("Feedback", 0, 80, 25, "%", "Feeds the echo back into itself. Higher settings give more repeats."),
        ("Reverb", 0, 65, 0, "%", "Adds room reflections around the dry guitar. A small amount gives a clean lead depth."),
        ("Room size", 0, 100, 55, "%", "Changes the size of the simulated room. Increase the reverb mix to hear it."),
        ("Damping", 0, 100, 50, "%", "Softens high frequencies in the reverb tail. Turn up for darker reflections.")]}
DEFAULT = {n: initial for items in GROUPS.values() for n, _, _, initial, _, _ in items}

# Every patch starts from a clean signal at the same master level.
PRESETS = {
    "Clear electric": ("Uncolored, dry electric", {}),
    "Acoustic studio": ("Bright strings, light body resonance", {
        "Body": 75, "Bass": -1.5, "Middle": -1, "Treble": 2, "Reverb": 5, "Room size": 27}),
    "Fusion clean": ("Clear attack, a little warmth and space", {
        "Bass": -1, "Middle": 1.5, "Ratio": 1.6, "Threshold": -18, "Attack": 26,
        "Release": 140, "Reverb": 6, "Room size": 32}),
    "Hollow jazz": ("Round neck-pickup tone for chords", {
        "Bass": 1.5, "Middle": 2, "Treble": -4.5, "Body": 12, "Reverb": 4, "Damping": 70}),
    "Glass rhythm": ("Lean lows and crisp, even chords", {
        "Bass": -3, "Middle": -1, "Treble": 2.5, "Ratio": 2.2, "Threshold": -23, "Attack": 18}),
    "Fingerstyle room": ("Acoustic-style warmth for light picking", {
        "Body": 55, "Middle": 1, "Treble": 0.5, "Reverb": 9, "Room size": 34, "Damping": 60}),
    "Tape echo": ("Clean single notes with dark room reflections", {
        "Treble": -1, "Delay mix": 17, "Delay time": 275, "Feedback": 27, "Reverb": 7, "Damping": 75}),
    "Edge of breakup": ("Mild drive that responds to picking", {
        "Drive": 5, "Middle": 1, "Treble": -1, "Reverb": 4}),
    "Wide lead": ("Smooth sustain and spaced repeats", {
        "Drive": 9, "Middle": 2, "Treble": -2, "Ratio": 1.7, "Threshold": -18,
        "Delay mix": 13, "Delay time": 350, "Feedback": 22, "Reverb": 8}),
    "Direct Strat": ("Centered, clean guitar with a fixed 6 dB lift for a Strat plugged straight into Line In", {
        "Input gain": 6}),
    "Even clean": ("Gentle peak control for a quiet guitar plugged straight into Line In", {
        "Input gain": 6, "Ratio": 3, "Threshold": -20, "Attack": 4, "Release": 115}),
    "Dreadnought strum": ("Broad steel-string chords with a low body resonance", {
        "Body": 58, "Soundboard": 80, "Body size": 84, "Middle": -1.5, "Treble": 0.5,
        "Reverb": 7, "Room size": 30, "Damping": 58}),
    "Parlor blues": ("Small, woody body with clear thumb-picked bass", {
        "Body": 25, "Soundboard": 76, "Body size": 14, "Bass": -2, "Middle": 1,
        "Treble": -1, "Reverb": 4, "Room size": 18, "Damping": 66}),
    "Nylon-style fingerpick": ("Rounded highs and a warm, close body sound; try the neck pickup", {
        "Body": 17, "Soundboard": 65, "Body size": 64, "Middle": 0.5, "Treble": -4.5,
        "Reverb": 12, "Room size": 50, "Damping": 76}),
    "Concert steel": ("Bright articulated picking in a medium-sized acoustic body", {
        "Body": 46, "Soundboard": 63, "Body size": 43, "Bass": -1.5, "Treble": 1.5,
        "Ratio": 1.5, "Threshold": -22, "Attack": 28, "Release": 155,
        "Reverb": 8, "Room size": 42}),
    "Chorus fusion": ("A clean, gently moving lead with a short echo", {
        "Chorus": 26, "Middle": 1.5, "Treble": -1, "Delay mix": 11,
        "Delay time": 215, "Feedback": 15, "Reverb": 5}),
    "Disco chops": ("Snappy muted sixteenths; try an in-between pickup position", {
        "Bass": -4, "Middle": -1.5, "Treble": 2, "Ratio": 3, "Threshold": -25,
        "Attack": 14, "Release": 75, "Reverb": 3, "Room size": 18}),
    "Reggae skank": ("Short upstroke chords with a light springy echo", {
        "Bass": -5, "Middle": 2.5, "Treble": 0.5, "Delay mix": 10,
        "Delay time": 130, "Feedback": 15, "Reverb": 6, "Room size": 30}),
    "Post-punk chorus": ("Cool, shimmering arpeggios with space between the notes", {
        "Bass": -2, "Middle": -1, "Treble": 1, "Chorus": 52,
        "Delay mix": 15, "Delay time": 285, "Feedback": 22, "Reverb": 8}),
    "Country slapback": ("Bright double-stops with one short repeat", {
        "Drive": 3, "Bass": -2, "Middle": 0.5, "Treble": 1.5, "Ratio": 2,
        "Threshold": -23, "Attack": 19, "Release": 95,
        "Delay mix": 20, "Delay time": 95, "Feedback": 4}),
    "Indie crunch": ("Open power chords with dry, mid-forward grit", {
        "Drive": 13, "Tightness": 30, "Cabinet": 36, "Bass": -1.5,
        "Middle": 2.5, "Treble": -0.5, "Reverb": 4, "Room size": 24}),
    "Classic heavy": ("British-style midrange bite for harmonized riffs", {
        "Drive": 17, "Tightness": 34, "Cabinet": 44, "Bass": -1, "Middle": 2.5,
        "Treble": 0.5, "Reverb": 5, "Room size": 32}),
    "Thrash rhythm": ("Fast, dry downstrokes with a lean, scooped midrange", {
        "Drive": 25, "Tightness": 81, "Cabinet": 52, "Bass": 0.5, "Middle": -3,
        "Treble": 1.5}),
    "Doom stack": ("Heavy, slow chords with loose lows and a dark cabinet", {
        "Drive": 32, "Tightness": 8, "Cabinet": 89, "Bass": 2, "Middle": 1.5,
        "Treble": -3.5, "Reverb": 6, "Room size": 54, "Damping": 78}),
    "Death metal grind": ("Dense, snarling mids behind a firm palm mute", {
        "Drive": 30, "Tightness": 68, "Cabinet": 78, "Bass": 0.5, "Middle": 2,
        "Treble": -0.5}),
    "Progressive chug": ("Tight low-string transients for syncopated riffs", {
        "Drive": 21, "Tightness": 96, "Cabinet": 60, "Bass": -1.5, "Middle": 1.5,
        "Treble": 1}),
    "Black metal tremolo": ("Lean bass and a bright, distant wash for fast single notes", {
        "Drive": 27, "Tightness": 72, "Cabinet": 28, "Bass": -3.5, "Middle": -2,
        "Treble": 2, "Reverb": 16, "Room size": 70, "Damping": 34}),
    "Melodic metal lead": ("Forward, sustained single notes with a trailing echo", {
        "Drive": 24, "Tightness": 44, "Cabinet": 63, "Bass": -1.5, "Middle": 3,
        "Treble": -1, "Delay mix": 16, "Delay time": 340, "Feedback": 24,
        "Reverb": 8, "Room size": 48}),
}

PRESET_FAMILIES = {
    "Clean & fusion": ("Clear electric", "Direct Strat", "Even clean", "Fusion clean", "Hollow jazz", "Chorus fusion"),
    "Acoustic": ("Acoustic studio", "Dreadnought strum", "Concert steel", "Parlor blues",
                 "Fingerstyle room", "Nylon-style fingerpick"),
    "Rhythm": ("Glass rhythm", "Disco chops", "Reggae skank", "Post-punk chorus",
               "Country slapback", "Indie crunch"),
    "Metal": ("Classic heavy", "Thrash rhythm", "Doom stack", "Death metal grind",
              "Progressive chug", "Black metal tremolo", "Melodic metal lead"),
    "Drive & echo": ("Edge of breakup", "Wide lead", "Tape echo"),
}
