# Galaxy Tab A8 Stand

A 3D-printable desk stand for the **Samsung Galaxy Tab A8 (SM-X205)** without a case. One dial drives the carriage up the rack. The other tilts the screen. A quarter-turn changes between landscape and portrait.

**[Download the B11 print kit](https://github.com/vortgo/galaxy-tab-a8-stand/raw/refs/heads/main/B11/B11_SM-X205.zip)** · [Русская версия](README.ru.md) · [Assembly STEP](B11/B11.step) · [Individual STLs](B11/stl) · [Parts list](B11/BOM.csv)

![B11 CAD render showing the tablet in landscape and the rear mechanism with the tablet removed](docs/images/stand.jpg)

> **Prototype.** The previous build used separate shims. B11 integrates both corrections into the carriage and has passed CAD checks. The new pair still needs a physical fit test. The latch slipped under load in an earlier trial. Verify retention with a secured dummy before putting a tablet in the stand.

## What's in the kit

| Feature | B11 |
| --- | --- |
| Carriage scale | 120–172 mm in 4 mm increments |
| Tilt | 0–45° in 5° increments |
| Orientation | Landscape and portrait, 90° apart |
| Parts | 36 numbered components plus latch guide 25L |
| Print layout | Six 3MF plates for a 256 × 256 mm bed |
| Prototype materials | PLA, 0.4 mm nozzle, printed shafts, gears and clips |

| Portrait position | Height and tilt controls |
| --- | --- |
| ![Portrait orientation, CAD render](docs/images/portrait.jpg) | ![Printed dials, clips and tilt gears, CAD render](docs/images/drive.jpg) |

## Print and assemble

1. **Extract the [kit](https://github.com/vortgo/galaxy-tab-a8-stand/raw/refs/heads/main/B11/B11_SM-X205.zip)** and open `Checklist.html` in a browser. Match the part numbers to the drawings. The tablet in the renders is a reference model.
2. **Slice the six [plates](B11/plates)** at 100% in millimetres. Keep objects separate. The 3MF files contain geometry only. Select the profile and supports for your printer. Clear supports from the gear teeth, clip slots and sliding faces before assembly.
3. **Fit the carriage before installing the base.** Slide 05 onto the lower end of 02. Align the rear ribs with the two grooves, test the full travel, then hold the carriage at 160 mm while seating the post. Both dials and the frame can be installed afterward.
4. **Open `Assembly.html` from the extracted folder.** The 44-step guide runs offline, with Russian text, rotatable models, playback and cutaway views. At step 39, dry-fit the small 25L stop before fastening it. Test the latch with the frame empty.
5. **Raise the carriage to 172 mm before rotating.** Check the catches and clips over a padded surface. Use a secured dummy of about 510 g for the first load test. See steps 43–44.

[![Step 14 of the offline manual showing the fork moving into the carriage](docs/images/assembly.jpg)](B11/Assembly.html)

### Upgrading from B10

Already have a working build with shims? Keep it. To switch to B11, print the **[matched post and carriage](B11/B11_02_05.3mf)**. The B11 carriage cannot slide over either end of the original B10 post. The pair is already included on plates 01 and 02 of the full kit.

The rear lands add **3.10 mm** and the right wall adds **0.60 mm**. The nominal rear gap is only **0.05 mm**. Test the fit before printing the rest. [Fit notes and measurements in Russian](B11/README.md)

## Design files

- [Build from source](docs/BUILD.md) · [Check the package](tools/check.py) · [Contributing](CONTRIBUTING.md)
- [Design history, B01–B11](docs/HISTORY.md) · [B10 print trials](B10/reprint/README.md) · [Third-party notices](THIRD_PARTY.md)

The current files live in [B11](B11). The root-level `stl`, `plates` and `cad` directories belong to the first prototype. Keep the revision directories together when rebuilding the CAD model.
