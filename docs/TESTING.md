# Testing and acceptance

Use two separate kinds of evidence: host checks prove specified software behavior;
hands-on tests prove the behavior of your assembled robot. Neither replaces the other.
No stage is pre-completed by this repository.

## Host verification before connecting hardware

From the repository root on Linux, with Python 3.11+ and `g++` installed:

```bash
python3 -m unittest discover -s tests -t . -v
python3 tools/check_repo.py
python3 -m compileall -q eve3 tools tests
```

The test suite includes a C++ harness that compiles and executes the actual Arduino
sketch against a fake core. It checks disabled outputs, corrupt/replayed frames,
heartbeat/command leases, cliffs, latches and head/drive exclusion. It is not an
ATmega binary or a bootloader test. The CI AVR job compiles the locked and enabled
sketch using `arduino:avr:mega` and the pinned AVR core.

For the website, Node 22 is the CI target; no npm dependencies are downloaded:

```bash
node tools/build_docs.mjs
python3 tools/check_site.py
node --check site/assets/site.js
node --test tests/*.test.mjs
```

The site check validates local files, links, fragments, source listings and offline
asset references. CI publishes the generated site as an artifact even when Pages
hosting is unavailable. A separate job checks the actual Jekyll Pages rendering.
See [Website](WEBSITE.md).

The progress tests cover empty defaults, persistence, dates, notes, export/import,
invalid input and blocked storage. The I2S setup tests prove configuration preservation,
backup behavior and the 32-bit stereo capture profile. CI also compiles its Device Tree
overlay. These checks do not prove physical microphone operation; accept both channels
and real speech at M13. With device-tree-compiler installed, compile locally without installing:

```bash
dtc -@ -I dts -O dtb -o /tmp/eve-inmp441.dtbo config/eve-inmp441-overlay.dts
```

## Simulation without electronics

In terminal 1:

```bash
./eve sim
```

In terminal 2, in the same directory:

```bash
EVE_SIM=1 ./eve status
EVE_SIM=1 ./eve ctl chat "who are you"
EVE_SIM=1 ./eve ctl drive left=40 right=40 seconds=1
```

Expect the chat to answer and the drive command to be refused by the shipped gates.
Simulation disables real serial, GPIO, camera, sound and external AI; data goes to
`data/sim`. It does not complete physical stages or unlock motion. Ctrl+C stops it.

## Hardware tests in order

Follow the exact commands and interactive tests in [Software setup](SETUP_GUIDE.md).
Run a stage's automatic check, perform its hands-on test, then record it only if
both passed. `./eve stage M04 done`, for example, records that specific test after
checks and an explicit builder confirmation; it does not repair or simulate hardware.

| Checkpoint | Expected observation | Stop when |
|---|---|---|
| M00–M02 | Install passes, face fullscreen, telemetry and fingerprint match | Any install, serial or firmware mismatch |
| M03 | Measured supply/current within component ratings; independent cutoff removes all four motor feeds | Unknown current, voltage sag, bank trip, hot wiring or any actuator feed stays live |
| M04 | Three ToF channels respond independently; level tilt is near zero; all three cliff channels detect an edge and an open signal | Missing/stale reading, unstable readings or an open signal reports safe |
| M05 | Obstacle/cliff/tilt/USB loss/estop block and stop | Any unsafe reading accepted or latch clears while unsafe |
| M07 | Supported wheels turn forward; timeout and every stop path work | Wrong direction, continued motion, sliding support |
| M08 | Manual home and small jogs stay within observed clearance | Rubbing, cable tension, fallen head, missed/slipped steps |
| M09–M16 | Each fitted feature behaves as described | Incorrect indicator, memory consent, repeated reminder or self-triggered speech |
| M17 | 30-minute attended run and safe restart | Any unexpected motion, stale input, power fault or unreliable stop |

Voice takes turns by default and can be slow. Optional echo cancellation requires
the real Pi and the M13 overlap/feedback test. The physical actuator cutoff and
direct CLI stop must remain accessible.

## Acceptance record

Keep a private record of source commit, firmware ID, component models, supply/current
measurements, sensor mounting height, floor types, head limits, stopping distance,
test date and any failures. Do not publish tokens, personal speech or private notes.

Measure time and travelled distance from fault onset to rest at the highest
approved PWM and representative load on each intended floor. Repeat normal stop,
front obstacle, physical cutoff and lost Pi–Mega link. Keep a rigid target clear
of people and allow space for a failed stop. Use the longest observed distance
plus a margin for distance-reading variation and sensor placement. Measure the
remaining gap at rest. Lower the approved speed, increase the obstacle stop
distance within the validated sensor range, or keep motion disabled if the
margin does not pass. Test only on a level, enclosed floor away from stairs,
people and pets. Re-test after changing wheels, mass, supply, sensor placement,
wiring, firmware or motor settings.
