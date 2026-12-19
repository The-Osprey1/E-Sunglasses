# Frame, version 0a

The first full 3D model of the glasses, built around the parts we already have:

- two Adafruit small light valves (36 x 36 mm, both films left on), mounted straight with the
  wire edge toward the temple arms;
- the Adafruit VEML7700 light sensor, standing upright in the bridge between the lenses and
  looking forward through a small window;
- the QT Py M0 in a clip-on box that slides onto the right arm, with two touch pads on its lid;
- the 15 mm stainless plate hinges and the small screws from the eyeglass repair kit.

![World side](pictures/view-front.png)

| Part | File to print | Notes |
| --- | --- | --- |
| Front | `stl/front-v0a.stl` | Prints world side down, exactly as the file lies |
| Bezel (x2) | `stl/bezel-l-v0a.stl`, `stl/bezel-r-v0a.stl` | Thin square rings that hold each valve in from the front |
| Arms (temples) | `stl/temple-l-v0a.stl`, `stl/temple-r-v0a.stl` | Print lying flat; the hinge pocket faces up |
| Electronics box | `stl/electronics-box-v0a.stl` | Open side up |
| Box lid | `stl/box-lid-v0a.stl` | Tongue side up, touch pad side down |

`step/glasses-frame-v0a-assembled.step` is the whole model put together. Fusion and
SolidWorks can both open it.

## Open it in Fusion (editable)

The model is made by a Fusion script, so every part arrives in Fusion with a normal timeline
you can edit.

1. Install Autodesk Fusion. It is free for students (education licence) and for personal use.
2. Copy the folder `cad/GlassesFrame` to your computer (the zip in the project files has it too).
3. In Fusion, open **Utilities > Add-Ins > Scripts and Add-Ins** (or press Shift+S).
4. Click the **+** button, choose **Script or add-in from device**, and pick the
   `GlassesFrame` folder.
5. Select **GlassesFrame** in the list and click **Run**. A new design opens with seven parts.
   A message lists each part with its volume; any line that says "failed" or "expected about"
   means something went wrong, so send a screenshot of it.

To lay the parts out flat for printing instead of put together, open `GlassesFrame.py` in
Notepad, change `SHOW_ASSEMBLED = True` to `False`, save, and run it again.

## Change a size

All the sizes are in the list called `P` near the top of `GlassesFrame.py`, each with a note.
Change a number, save, and run the script again; it makes a fresh design each time. The ones to
check first:

| Size | Now | How to measure |
| --- | --- | --- |
| `pd` | 64 mm | Distance between the centres of your pupils. A ruler and a mirror works |
| `front_w` | 140 mm | Width across your face at the temples, plus about 5 mm |
| `leaf_len`, `leaf_w`, `leaf_t`, `hole_1`, `hole_2` | 6, 4, 0.9, 1.9, 4.4 mm | Calipers on one hinge leaf (guesses until measured) |
| `stack_t` | 2.2 mm | Calipers on the light valve's thickness |
| `sensor_window_y` | 0 | Moves the sensor window if it doesn't line up with the chip |

If you edit `recipe.py` in this folder instead, run `python make_fusion_script.py` to rebuild
`GlassesFrame.py`, and `python preview_cadquery.py out` to remake the STL and STEP files.

## Print settings (first fit test)

- PLA for the fit test, PETG or nylon for glasses you actually wear.
- 0.2 mm layers, 3 walls, 20% infill. No supports needed.
- The front's lens pockets open toward the bed. Their small ledges bridge fine.

## Putting it together

1. Drop each light valve into its pocket from the world side, wire edge toward the arm.
   The wires go through the slot beside the lens to the eye side.
2. Press a bezel over each valve. A small drop of glue in two corners holds it.
3. Lay the valve wires in the groove on the eye side, up and along the top of the frame to the
   right end.
4. Stick the light sensor into the bridge pocket, chip facing forward through the window,
   with its cable plugged in at the top. Run the cable along the same top groove.
5. Screw a hinge leaf into each hinge block and the other leaf into each arm
   (pilot holes are sized for the repair kit's screws).
6. Slide the electronics box onto the right arm from the front, before fitting that hinge.
   Put the QT Py inside with its USB port at the back opening, bring the wires in through the
   front notch, and press the lid on.
7. For the touch pads, stick copper tape into the two square dips on the lid and solder a
   wire from each (through the small hole) to A0 and A1.

## Known limits of v0a

- Hinge sizes are guesses until the hinges are measured.
- The sensor window position assumes the chip sits in the middle of the board.
- The front is chunky (about 20 g if printed solid) so it is easy to print and handle; it can
  be thinned once the fit is right.
- Stick-on silicone nose pads will make it more comfortable than bare plastic.

## Files

- `cad/recipe.py`: every size and shape, used by both builders below.
- `cad/fusion_backend.py` and `cad/make_fusion_script.py`: make `cad/GlassesFrame/GlassesFrame.py`.
- `cad/preview_cadquery.py` and `cad/render_preview.py`: build the same parts outside Fusion
  (needs `pip install cadquery matplotlib`) for STL, STEP and the pictures.
