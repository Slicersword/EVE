# EVE home companion roadmap

This roadmap describes a safe, staged direction for EVE as a household companion. It is a
proposal and prioritization document, not a claim that these capabilities are implemented.
The current Pi 4 + Arduino Mega build remains the source of truth; do not enable new
actuators or autonomous behavior merely because a roadmap item exists.

## Product goal

EVE should be a helpful, approachable indoor companion that can converse locally,
understand its surroundings, move only within verified safety limits, and assist with
small household routines. It should remain useful without cloud access and should make
camera, microphone, memory, and remote-control activity visible and controllable.

## Priority order

### P0 — Make the current prototype dependable

- Complete the existing M00–M17 commissioning process on the actual assembled robot.
- Measure loaded supply voltage, peak current, motor stall current, thermal behavior,
  braking/coasting distance, and audio amplifier limits.
- Verify every distance, cliff, tilt, touch, camera, microphone, and actuator-cutoff
  channel independently at its final mounting position.
- Test normal stop, emergency stop, sensor loss, stale telemetry, serial disconnect,
  heartbeat timeout, reboot, and power restoration.
- Keep movement attended, bounded, slow, and disabled by default until physical
  acceptance is recorded.

**Exit criteria:** the physical build passes its documented acceptance tests; all
measurements and hardware identities are recorded privately; no software-only test is
treated as proof of physical safety.

### P1 — Better companion interaction

- Improve multilingual English, Hindi, and Marathi conversation while preserving a
  reliable offline command path.
- Add explicit conversation states (wake, listen, think, speak, mute, sleep) and
  visible microphone/camera indicators.
- Add configurable household profiles only with explicit enrollment and consent.
- Make memory opt-in, inspectable, editable, and deletable; distinguish temporary
  conversation context from durable notes.
- Add configurable quiet hours, guest mode, and a clear physical microphone mute.
- Keep generated AI output separate from the allow-listed command interface. Model
  output must never become shell commands, arbitrary code, or direct motor commands.

**Exit criteria:** language and wake-word tests pass in representative household noise;
privacy controls work offline; an AI failure cannot bypass command validation.

### P2 — Instrumentation and safer mobility foundation

- Add wheel encoders and calibrated odometry before attempting mapping or route planning.
- Add a documented robot footprint, sensor transforms, timestamp/freshness checks,
  and a repeatable calibration procedure.
- Evaluate a supported ROS 2 integration only after confirming Pi 4 resource budgets,
  driver availability, and a maintainable interface to the existing Mega controller.
- If ROS 2 is adopted, evaluate Nav2 for localization and path planning and a
  Collision Monitor as an additional software stop/slow layer.
- Preserve the Mega's independent watchdog, command lease, stop latch, and physical
  actuator-power cutoff. Navigation software must not replace these protections.
- Add hardware-appropriate cliff/drop coverage and validate blind spots; current
  three-channel sensing is not proof of protection around every stair or edge.

**Exit criteria:** measured odometry is repeatable; transforms and sensor timing are
validated; obstacle tests cover people, pets, low objects, cables, glass/reflective
surfaces, and edge cases in a controlled test area. No unattended roaming yet.

### P3 — Mapping and supervised room navigation

- Build and save a map only after odometry and sensor integration are stable.
- Label rooms and named safe destinations with owner review.
- Support supervised point-to-point navigation at a conservative speed.
- Stop safely on localization loss, blocked paths, unexpected sensor data, network
  loss, or an invalid map; require an explicit operator recovery.
- Keep stairs, thresholds, wet floors, crowded spaces, and unvalidated surfaces out
  of the approved operating area.

**Exit criteria:** repeated route trials succeed in the same approved environment;
dynamic obstacle and recovery tests pass; stopping distances are measured; an owner
can pause and physically disable motion at any time.

### P4 — Docking, battery and household assistance

- Select a battery system with a documented cell configuration, protection,
  temperature monitoring, charger, fusing, and power budget.
- Add battery state-of-charge monitoring and low-battery safe-return behavior.
- Design a mechanically stable charging dock with protected contacts and verified
  alignment; charging must be disabled on detected faults or unsafe temperature.
- Only after docking and charging are independently tested should EVE attempt
  automatic return-to-dock.
- Add optional household routines such as timed reminders, room-to-room message
  delivery, and supervised item-location assistance without claiming object
  manipulation unless suitable hardware exists.

**Exit criteria:** battery, charger, dock, thermal, contact, and recovery tests pass
under realistic repeated cycles. The existing two regulated 5 V banks are not a
battery-management or autonomous-charging system.

## Architecture guardrails

1. **Safety authority:** a physical actuator cutoff and independent low-level
   controller remain authoritative. AI, web UI, cloud services, and ROS nodes cannot
   override stop latches, leases, or hardware limits.
2. **Fail closed:** stale, missing, contradictory, or out-of-range sensor data means
   no motion. Recovery requires diagnosis and an explicit operator action.
3. **Least privilege:** separate perception, conversation, memory, network, and
   actuator interfaces. Authenticate remote control; keep the API loopback-only by
   default.
4. **Privacy by default:** process audio/video locally where practical; do not store
   raw media by default; show clear camera/microphone status; provide physical mute
   and shutter controls; obtain consent before identifying household members.
5. **No self-modifying control:** language models may propose a supported intent, but
   deterministic validation decides whether it is allowed. Never execute model
   output as code or unrestricted commands.
6. **Evidence before claims:** distinguish implemented, software-tested, hardware-
   tested, and certified capabilities. CI cannot certify wiring, stopping distance,
   sensor coverage, or household safety.

## Current gaps to close before calling EVE autonomous

The current build has bounded movement and local face following, but does not yet
provide wheel-encoder odometry, SLAM/maps, room navigation, automatic docking,
battery state-of-charge monitoring, automatic charging, or verified all-direction
cliff protection. These are future projects, not enabled features. See
[Capabilities](CAPABILITIES.md), [Safety](SAFETY.md), [Known limitations](KNOWN_LIMITATIONS.md),
and [Build choices](DECISIONS.md).

## Recommended next implementation sequence

1. Finish and document physical acceptance of the existing build.
2. Add encoder hardware and test odometry while the chassis is safely supported.
3. Establish a sensor/transform and logging baseline.
4. Prototype ROS 2 integration without enabling motor output.
5. Validate localization and navigation in simulation, then a physically controlled
   test area with an operator and accessible cutoff.
6. Consider docking only after mobility, battery, and charging hardware are separately
   validated.

Do not skip a stage to make a feature appear complete. The safest useful home companion
is one whose limits are clear and whose stop behavior is more dependable than its AI.
