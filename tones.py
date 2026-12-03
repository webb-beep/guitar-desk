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
        ("Fuzz", 0, 100, 0, "%", "Blends harder clipping into the drive sound for a grainier, more sustained note. Works when Drive is above zero."),
        ("Soundboard", 0, 100, 0, "%", "Adds resonances shaped like an acoustic guitar top. Turn up for a more woody response to a pluck."),
        ("Body size", 0, 100, 50, "%", "Shifts the soundboard resonances. Smaller values favor higher resonances; larger ones bring out the lower body tones."),
        ("Tightness", 0, 100, 0, "%", "Trims bass going into the drive stage. Increase it for more defined palm mutes with high gain."),
        ("Cabinet", 0, 100, 0, "%", "Shapes the speaker sound of a driven tone. Adjust it to change the low-mid weight and high-frequency bite."),
        ("Chorus", 0, 100, 0, "%", "Blends a slowly modulated copy with the original guitar. Try a little for shimmering clean chords.")],
    "Strings": [
        ("Octave string", 0, 100, 0, "%", "Layer a voice one octave up over the original pick attack. Try a little for a 12-string or more for mandolin-like lines."),
        ("Twin strings", 0, 100, 0, "%", "Blend a short, slightly detuned second voice with each note for paired strings."),
        ("Banjo head", 0, 100, 0, "%", "Bring out hollow drumhead resonances and trim the low end for a banjo-like snap."),
        ("Shorten ring", 0, 100, 0, "%", "Keep the start of each pluck and pull down the sustained part. Useful for rolls and short mandolin chops.")],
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
    "Five-string roll": ("Bright banjo-style snap for alternating finger rolls; pick near the bridge", {
        "Banjo head": 95, "Shorten ring": 65, "Bass": -2, "Middle": 1, "Treble": 1, "Reverb": 0}),
    "Open-back frailing": ("A rounder, woody banjo voice for brushed chords and thumb accents", {
        "Banjo head": 64, "Shorten ring": 68, "Soundboard": 48, "Body size": 18,
        "Treble": -2, "Reverb": 5, "Room size": 21}),
    "Twelve-string jangle": ("A bright octave course over the original strings for ringing open chords", {
        "Octave string": 43, "Twin strings": 38, "Bass": -1.5, "Treble": 2, "Reverb": 5}),
    "Twelve-string folk": ("A gentler octave shimmer with a woody steel-string body for arpeggios", {
        "Octave string": 30, "Twin strings": 24, "Soundboard": 54, "Body size": 62,
        "Body": 28, "Reverb": 5, "Room size": 32}),
    "Mandolin chop": ("A high, doubled voice with a short bark; try clipped offbeat chords", {
        "Octave string": 87, "Twin strings": 58, "Shorten ring": 83,
        "Bass": -6, "Middle": 2, "Soundboard": 33, "Body size": 6}),
    "Mandolin tremolo": ("A singing pair of bright strings for repeated picking on the upper frets", {
        "Octave string": 72, "Twin strings": 72, "Shorten ring": 24, "Bass": -5,
        "Treble": 1.5, "Soundboard": 40, "Body size": 12, "Reverb": 8, "Room size": 37}),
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
        "Input gain": 8, "Drive": 25, "Fuzz": 12, "Tightness": 34, "Cabinet": 44, "Bass": -1, "Middle": 2.5,
        "Treble": 0.5, "Reverb": 5, "Room size": 32}),
    "Thrash rhythm": ("Fast, dry downstrokes with a lean, scooped midrange", {
        "Input gain": 12, "Drive": 33, "Fuzz": 36, "Tightness": 75, "Cabinet": 52, "Bass": 0.5, "Middle": -2,
        "Treble": 1.5}),
    "Doom stack": ("Heavy, slow chords with loose lows and a dark cabinet", {
        "Input gain": 9, "Drive": 35, "Fuzz": 78, "Tightness": 8, "Cabinet": 89, "Bass": 2, "Middle": 1.5,
        "Treble": -3.5, "Reverb": 6, "Room size": 54, "Damping": 78}),
    "Death metal grind": ("Dense, snarling mids behind a firm palm mute", {
        "Input gain": 10, "Drive": 34, "Fuzz": 50, "Tightness": 68, "Cabinet": 78, "Bass": 0.5, "Middle": 2,
        "Treble": -0.5}),
    "Progressive chug": ("Tight low-string transients for syncopated riffs", {
        "Input gain": 12, "Drive": 30, "Fuzz": 20, "Tightness": 83, "Cabinet": 60, "Bass": -1.5, "Middle": 1.5,
        "Treble": 1}),
    "Black metal tremolo": ("Lean bass and a bright, distant wash for fast single notes", {
        "Input gain": 9, "Drive": 32, "Fuzz": 55, "Tightness": 72, "Cabinet": 28, "Bass": -3.5, "Middle": -2,
        "Treble": 2, "Reverb": 16, "Room size": 70, "Damping": 34}),
    "Melodic metal lead": ("Forward, sustained single notes with a trailing echo", {
        "Input gain": 8, "Drive": 32, "Fuzz": 16, "Tightness": 44, "Cabinet": 63, "Bass": -1.5, "Middle": 3,
        "Treble": -1, "Delay mix": 16, "Delay time": 340, "Feedback": 24,
        "Reverb": 8, "Room size": 48}),
    "Sludge fuzz": ("Slow riffs with a thick, ragged edge and almost no room tail", {
        "Input gain": 12, "Drive": 36, "Fuzz": 96, "Cabinet": 74, "Bass": 2, "Middle": 3, "Treble": -2}),
    "Industrial teeth": ("Clipped, mid-forward stabs with a short metallic repeat", {
        "Input gain": 10, "Drive": 34, "Fuzz": 86, "Tightness": 62, "Cabinet": 48,
        "Middle": 3, "Treble": 1, "Delay mix": 12, "Delay time": 57, "Feedback": 12}),
    "Metalcore stop-start": ("Focused palm mutes with a dry cutoff when the strings are muted", {
        "Input gain": 13, "Drive": 31, "Fuzz": 32, "Tightness": 91, "Cabinet": 55,
        "Bass": 1, "Middle": 0.5, "Treble": 2}),
    "Clear horizon": ("Clean pick attack out front, with a soft halo behind each note", {
        "Chorus": 24, "Delay mix": 15, "Delay time": 370, "Feedback": 27,
        "Reverb": 12, "Room size": 75, "Damping": 62}),
    "Tidal chorus": ("Deep chorus on ringing chords with just a little room", {
        "Chorus": 100, "Middle": -1, "Treble": 1.5, "Reverb": 9, "Room size": 45}),
    "Empty cathedral": ("A single pluck hangs in a huge bright hall", {
        "Bass": -2, "Reverb": 51, "Room size": 98, "Damping": 32}),
    "Orbital repeats": ("Long distinct echoes circle a clean, lightly chorused note", {
        "Chorus": 35, "Delay mix": 49, "Delay time": 620, "Feedback": 68,
        "Reverb": 16, "Room size": 76, "Damping": 58}),
    "Velvet nebula": ("Dark, heavily modulated chords dissolve into overlapping trails", {
        "Treble": -3, "Bass": -2, "Chorus": 92, "Delay mix": 42, "Delay time": 475,
        "Feedback": 60, "Reverb": 44, "Room size": 97, "Damping": 78}),
    "Shoegaze bloom": ("Fuzzy sustained chords spreading into a broad chorus and reverb wash", {
        "Input gain": 6, "Drive": 22, "Fuzz": 38, "Cabinet": 32, "Bass": -2,
        "Chorus": 74, "Delay mix": 29, "Delay time": 315, "Feedback": 48,
        "Reverb": 38, "Room size": 89, "Damping": 61}),
}

PRESET_FAMILIES = {
    "String instruments": ("Five-string roll", "Open-back frailing", "Twelve-string jangle",
                           "Twelve-string folk", "Mandolin chop", "Mandolin tremolo"),
    "Clean & fusion": ("Clear electric", "Direct Strat", "Even clean", "Fusion clean", "Hollow jazz", "Chorus fusion"),
    "Acoustic": ("Acoustic studio", "Dreadnought strum", "Concert steel", "Parlor blues",
                 "Fingerstyle room", "Nylon-style fingerpick"),
    "Rhythm": ("Glass rhythm", "Disco chops", "Reggae skank", "Post-punk chorus",
               "Country slapback", "Indie crunch"),
    "Metal": ("Classic heavy", "Thrash rhythm", "Doom stack", "Death metal grind",
              "Progressive chug", "Black metal tremolo", "Melodic metal lead",
              "Sludge fuzz", "Industrial teeth", "Metalcore stop-start"),
    "Ethereal": ("Clear horizon", "Tidal chorus", "Empty cathedral", "Orbital repeats",
                 "Velvet nebula", "Shoegaze bloom"),
    "Drive & echo": ("Edge of breakup", "Wide lead", "Tape echo"),
}

# Bass patches are grouped where they are defined so new tones appear in the library.
BASS_LIBRARY = {
    "Clean & studio": {
        "Direct bass": ("Dry, full-range bass with natural finger dynamics", {}),
        "Session fingerstyle": ("Even fingerpicked notes with a little midrange definition", {"Ratio": 2.8, "Threshold": -23, "Attack": 22, "Release": 125, "Middle": 1.5, "Treble": -1}),
        "Five-string clarity": ("Controlled lows and a clear edge for low B runs", {"Bass": -2, "Middle": 2, "Treble": 1, "Ratio": 2, "Threshold": -20, "Attack": 30}),
        "Fretless singing lead": ("Singing mids, rounded attack and a small room", {"Middle": 3.5, "Treble": -2, "Chorus": 14, "Reverb": 5, "Room size": 24}),
    },
    "Soul & jazz": {
        "Flatwound soul": ("Dark, even fingerstyle with a soft top end", {"Bass": 1, "Treble": -7, "Cabinet": 42, "Ratio": 3, "Threshold": -24, "Attack": 9}),
        "Walking quartet": ("Woody mids and a short room for walking lines", {"Middle": 2, "Treble": -4, "Body": 15, "Reverb": 5, "Room size": 18}),
        "Neo-soul pocket": ("Warm sustained lows with just a touch of movement", {"Bass": 2, "Treble": -2, "Ratio": 3, "Threshold": -26, "Release": 180, "Chorus": 9}),
        "Muted thumb": ("A close, dry thump for palm-muted thumb picking", {"Bass": 2, "Treble": -9, "Cabinet": 60, "Ratio": 2.5, "Attack": 4}),
    },
    "Funk & dance": {
        "Slap and pop": ("Scooped mids with a bright pop and a firm low end", {"Bass": 2, "Middle": -3, "Treble": 3.5, "Ratio": 3, "Attack": 25, "Release": 85}),
        "Disco octaves": ("Defined octave jumps with a quick compressor release", {"Middle": 1.5, "Treble": 2, "Ratio": 3.5, "Threshold": -24, "Attack": 15, "Release": 62}),
        "Finger funk": ("Mid-forward attack for syncopated sixteenths", {"Bass": -1, "Middle": 3, "Treble": 1, "Ratio": 2, "Attack": 32, "Release": 78}),
        "Chic chorus": ("Glossy moving highs over a clean disco pulse", {"Chorus": 35, "Treble": 2, "Middle": -1, "Ratio": 2.5, "Release": 85}),
    },
    "Rock & punk": {
        "Pick-driven punk": ("Dry, bright pick attack with a little grind", {"Drive": 9, "Cabinet": 26, "Middle": 2.5, "Treble": 2, "Tightness": 24}),
        "Tube rock": ("Thick low mids and rounded overdrive", {"Drive": 12, "Cabinet": 55, "Bass": 1, "Middle": 2, "Treble": -1.5}),
        "Garage fuzz": ("A ragged, saturated edge for repeating riffs", {"Drive": 25, "Cabinet": 50, "Middle": 3, "Treble": -2}),
        "Post-punk pulse": ("Chorused pick lines with a short echo", {"Bass": -1, "Middle": 2, "Chorus": 48, "Delay mix": 8, "Delay time": 155, "Feedback": 10}),
    },
    "Heavy & metal": {
        "Modern metal clank": ("Firm low strings and bright, metallic attack", {"Drive": 17, "Tightness": 50, "Cabinet": 36, "Bass": 1, "Middle": 2.5, "Treble": 2}),
        "Doom bass": ("Slow, thick distortion with a dark speaker sound", {"Drive": 30, "Cabinet": 82, "Bass": 3, "Middle": 1, "Treble": -4}),
        "Thrash pick": ("Focused grit for rapid alternate picking", {"Drive": 14, "Tightness": 64, "Cabinet": 30, "Middle": 3.5, "Treble": 1.5}),
        "Prog articulation": ("Controlled attack for stop-start low riffs", {"Drive": 7, "Tightness": 38, "Cabinet": 24, "Ratio": 2.5, "Attack": 24, "Release": 75, "Middle": 2}),
    },
    "Dub & space": {
        "Roots dub": ("Deep, rounded notes with a very dark top", {"Bass": 3, "Middle": -2, "Treble": -10, "Cabinet": 65, "Ratio": 2}),
        "Tape dub": ("Dark, spaced repeats for sparse lines", {"Treble": -6, "Cabinet": 44, "Delay mix": 21, "Delay time": 365, "Feedback": 34}),
        "Ambient harmonics": ("Shimmering upper-register harmonics with long tails", {"Bass": -2, "Treble": 3, "Chorus": 42, "Reverb": 22, "Room size": 74, "Delay mix": 14, "Delay time": 420}),
        "Chorus ballad": ("Warm, slowly moving sustained notes", {"Chorus": 58, "Middle": 1, "Treble": -1, "Reverb": 7, "Room size": 40, "Ratio": 1.8}),
    },
}
for patches in BASS_LIBRARY.values():
    PRESETS.update(patches)
LIBRARIES = {"Guitar": PRESET_FAMILIES, "Bass": BASS_LIBRARY}

# Count from the fretboard end of the switch, as shown in Guitar Desk.
STRAT_POSITIONS = {
    1: "neck pickup, all the way toward the fretboard",
    2: "neck + middle, one click from the neck end",
    3: "middle pickup, center click",
    4: "middle + bridge, one click from the bridge end",
    5: "bridge pickup, all the way toward the bridge",
}
GUITAR_PICKUPS = {
    "Five-string roll": 5, "Open-back frailing": 3, "Twelve-string jangle": 4,
    "Twelve-string folk": 2, "Mandolin chop": 5, "Mandolin tremolo": 3,
    "Sludge fuzz": 1, "Industrial teeth": 5, "Metalcore stop-start": 5,
    "Clear horizon": 2, "Tidal chorus": 4, "Empty cathedral": 1,
    "Orbital repeats": 3, "Velvet nebula": 2, "Shoegaze bloom": 5,
    "Clear electric": 2, "Direct Strat": 1, "Even clean": 2,
    "Fusion clean": 1, "Hollow jazz": 1, "Chorus fusion": 2,
    "Acoustic studio": 2, "Dreadnought strum": 3, "Concert steel": 4,
    "Parlor blues": 3, "Fingerstyle room": 2, "Nylon-style fingerpick": 1,
    "Glass rhythm": 4, "Disco chops": 4, "Reggae skank": 3,
    "Post-punk chorus": 4, "Country slapback": 5, "Indie crunch": 5,
    "Classic heavy": 5, "Thrash rhythm": 5, "Doom stack": 1,
    "Death metal grind": 5, "Progressive chug": 5, "Black metal tremolo": 5,
    "Melodic metal lead": 1, "Edge of breakup": 2, "Wide lead": 1, "Tape echo": 3,
}
BASS_PICKUPS = {
    "Direct bass": "balance both pickups", "Session fingerstyle": "favor the neck pickup",
    "Five-string clarity": "favor the bridge pickup", "Fretless singing lead": "favor the bridge pickup",
    "Flatwound soul": "use the neck pickup", "Walking quartet": "favor the neck pickup",
    "Neo-soul pocket": "favor the neck pickup", "Muted thumb": "use the neck pickup",
    "Slap and pop": "balance both pickups", "Disco octaves": "balance both pickups",
    "Finger funk": "favor the bridge pickup", "Chic chorus": "balance both pickups",
    "Pick-driven punk": "favor the neck pickup", "Tube rock": "favor the neck pickup",
    "Garage fuzz": "favor the bridge pickup", "Post-punk pulse": "favor the bridge pickup",
    "Modern metal clank": "favor the bridge pickup", "Doom bass": "favor the neck pickup",
    "Thrash pick": "favor the bridge pickup", "Prog articulation": "balance both pickups",
    "Roots dub": "use the neck pickup", "Tape dub": "favor the neck pickup",
    "Ambient harmonics": "favor the bridge pickup", "Chorus ballad": "balance both pickups",
}


def tone_tooltip(instrument, name, factory):
    description = PRESETS[name][0] if factory else "Saved personal tone"
    if instrument == "Guitar":
        position = GUITAR_PICKUPS[name] if factory else 2
        hint = f"Try position {position} ({STRAT_POSITIONS[position]})."
    else:
        blend = BASS_PICKUPS[name] if factory else "balance both pickups"
        hint = f"With two pickups, {blend}."
    return f"{description}\n{hint}"
