# Production files

Use a fresh working directory created by scripts/start.py. Run project commands there. The reference environment uses Blender 5.3.1, Python with NumPy, SciPy, SoundFile, Pillow and OpenCV, and FFmpeg with ffprobe and libx264. The exact fonts are macOS supplemental fonts. When needed on another OS, change the font paths in titles.py and studio.py to equivalent installed faces and check widths. The project files use relative paths.

## New production

Use the starter to author a new connected set. The small pressure instrument in scene.py is a code example. Replace it and film.json with the actual subject. Do not render the example as part of the normal workflow.

- Set `frames` to 30 times the requested seconds, normally 1440. One-based frame i corresponds to (i−1)/30 seconds. All new project cues use final seconds. Write the narration and place the key action times before blocking geometry.
- Each `camera` row is [seconds, x, y, z, aimX, aimY, aimZ, lensMM, rollDegrees, fStop]. Optionally append the focus distance to every row. Start at or before zero and cover the last frame. The monotone spline in studio.py bakes one camera key per frame. Put a key before and after the closest pass. Keep the camera and aim apart.
- Use studio.py for box, loft, wire, cylinders, mesh, procedural metal, worn paint, practical lights, object movement and lens setup. Geometry is Z-up. The source colors are scene-linear. Keep scene.py's final save(cfg). Put independent motion on parents and local details on children. Author contact, recoil and a secondary motion where the story depends on physics.
- `markers` use [second, label]. `cards` use [start, end, kicker, main line, size]. Add tracking and special graphics in titles.py. For world-locked graphics, project vertices using the evaluated camera like the end of master/surface.py. Render the graphics after grading so type stays crisp.
- Use a timed mono vo.wav, or put the unedited narration in take.wav and write phrases.json as a list of [sourceIn, sourceOut, desiredFirstSyllable, tempoFactor] in seconds. Group continuous speech into one phrase. Leave roughly 80 ms before and 130 ms after the speech in silence. Run `python3 pace.py` for the latter route. Align subtitles to the final speech.
- `pads` use [start, length, MIDI notes array, gain]. `pulses` use [start, count, interval]. `events` use [time, kind, gain, Hz, duration, pan]. Kinds include steel, drum, bell, impact, air and pull. Pan runs from −1 to 1. For pull the event is the center and duration is the half-width. For rings duration controls decay. Add original location sounds and specialized physical effects in sound.py. Use master/knocks.py for resonant contact design. The starter mixes vo.wav with effects, reverb, ducking and music. The optional --preview flag permits an effects-only mix during production.

For a finished film, run the following after authoring the project. Select DEVICE=CPU where Metal is unavailable. Choose another supported Cycles backend as needed.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
python3 sound.py
"$B" -b --python-exit-code 1 -P scene.py
DEVICE=METAL "$B" -b Scene.blend --python-exit-code 1 -P render.py -o "$PWD/frames/####" -a
python3 finish.py
python3 check.py
```

## Reference reconstruction

The master source includes build.py, base.py, mine.py, surface.py, score.py, knocks.py, titles.py, flow.json, narration.txt, and pack48.py so you can rebuild Undertow-48.blend locally with Blender -b -P build.py. Use it directly in place of Scene.blend for the render, finish and check commands. `build.py` rebuilds the original layout, reading base.py, mine.py and surface.py. If rebuilding in the working copy, run Blender in background with `-P build.py`, then open the resulting Undertow.blend in background with `-P pack48.py` to produce Undertow-48.blend. The prebuilt scene already has these settings.

Preserve the master’s legacy timing. The original animation, shader keys, graphics and projected canal paths use the original 24 fps authoring clock. Play the resulting 1,440 frames at 30 fps. Keep the old divisors inside master source. The master score and knocks already account for the faster playback. Do not apply a second speed change. If changing the master camera, rebuild flow.json with the geometry. The included mix.wav is ready. To remix, run knocks.py then score.py and use FFmpeg loudnorm with I=-14.3, TP=-1.65 and LRA=9 on raw.wav at 48 kHz.

## Finishing and continuity

Use 1280 × 640, Cycles, AgX Medium High Contrast, 0.48 shutter, three bounces and denoising for the reference look. Five samples was the production baseline. Increase samples on difficult reflections or volumetric flicker when warranted. finish.py expects native 1280 × 640 numbered PNGs and a 48 kHz stereo PCM WAV with 1,600 samples per frame. It applies motion-compensated denoising, local contrast, softened highlights, a cool black lift, mild grain, vignette and graphics before H.264 CRF 14 and AAC 256k export.

The renderer skips existing full-size PNGs. Preserve completed frames for a resume. Use a fresh output folder for revised geometry. Keep any reduced-resolution previews separate from frames/. For an interrupted render check the last PNG for completeness. Use Blender -s FIRST -e LAST -a to resume a range. Record the project path, completed ranges, voice file and next command when a long job pauses.

For a delivered film, check.py reads export.mp4, writes sequence.jpg, motion.jpg and review.json, and measures the mix. Review the flagged movements for jumps, camera collisions and accidental occlusion. Inspect fine lettering, lit edges and fast passes at normal playback. Listen for clipped syllables, stretched sibilants and effects masking the voice. The approved master measured −14.5 LUFS integrated and −1.6 dB true peak. A numerical pass alone cannot establish visual continuity. Deliver the requested export, captions and editable scene as appropriate.
