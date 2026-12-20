# Antuna Remote

A physical remote for Apple TV, built around the Antuna app: clicky
buttons for up, down, left, right, select, back and play/pause, where up
and down change channel while live TV plays. No number pad. This repo holds
the PCB, the enclosure and the firmware. The app lives in a separate,
private repo named antenna.

Antuna Remote is the name people see. The repo is
github.com/OlofLoov/antuna-remote-controller and is public: nothing from the
private app repo beyond its specs' requirement names goes in here.

## Commands

```sh
openspec validate --all --strict           # specs and changes; npm install -g @fission-ai/openspec@1.16.0
scripts/check-spec-refs.sh                 # every cited requirement exists in openspec/specs or an active change
scripts/fast-checks.sh                     # what the pre-push hook runs
shellcheck scripts/*.sh scripts/githooks/* .claude/hooks/*.sh
actionlint
kicad-cli sch erc --severity-error --exit-code-violations hardware/pcb/antuna-remote/antuna-remote.kicad_sch   # KiCad 10.0.8
kicad-cli sch export netlist -o /tmp/antuna.net hardware/pcb/antuna-remote/antuna-remote.kicad_sch            # nets to review against design.md
scripts/build-board.sh                     # rebuild the board from the schematic and hardware/pcb/layout/build_board.py (drops tracks)
scripts/route-board.sh                     # autoroute with Freerouting 2.5.0 (Java 21+, `brew install openjdk`), refill pours
kicad-cli pcb drc --schematic-parity --severity-error --exit-code-violations hardware/pcb/antuna-remote/antuna-remote.kicad_pcb   # CI and pre-push run it
scripts/build-fab.sh                       # Gerber and drill zip, JLCPCB BOM and placement, and sourcing.md (every part by supplier, from hardware/pcb/fab/sourcing.tsv) in hardware/pcb/out; CI attaches them to each run as fab-outputs
scripts/fetch-kicad-models.sh              # copy a new footprint's KiCad 3D model into hardware/pcb/lib/models/kicad (committed)
python3 hardware/pcb/lib/models/make_models.py   # bodies drawn from datasheets for parts without a usable model
scripts/fetch-datasheets.sh                # vendor PDFs from docs/datasheets/manifest.tsv, kept out of git
scripts/build-mockup.sh                    # shell prototype and key caps as STEP and STL in hardware/enclosure/out, the board checked against it and each part checked for mid-air starts and cantilevers (build123d 0.13.0 through uv, `brew install uv`)
scripts/render.sh out                      # schematic, board and enclosure PNGs; CI does this per commit (renders branch)
scripts/update-renders.sh                  # redraw docs/renders; commit it with any change to the schematic, board, library or enclosure
```

On macOS `kicad-cli` is `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`.
Firmware builds with the nRF Connect SDK that `firmware/west.yml` pins
(v3.4.3). Install it once with Nordic's CLI, then build and flash from the
SDK folder:

```sh
brew install --cask nrfutil && nrfutil install sdk-manager device
nrfutil sdk-manager install v3.4.3         # SDK and toolchain in /opt/nordic/ncs
cd /opt/nordic/ncs/v3.4.3
nrfutil sdk-manager toolchain launch --ncs-version v3.4.3 -- west build -b nrf54l15dk/nrf54l15/cpuapp <repo>/firmware/bench -d ~/build-antuna-bench
nrfutil sdk-manager toolchain launch --ncs-version v3.4.3 -- west flash -d ~/build-antuna-bench   # add --erase to drop stored bonds
# the rev A board, over the Tag-Connect cable from the kit's debug-out header, with cells in the remote:
nrfutil sdk-manager toolchain launch --ncs-version v3.4.3 -- west build -b antuna_remote/nrf54l10/cpuapp <repo>/firmware/bringup -d ~/build-antuna-bringup -- -DBOARD_ROOT=<repo>/firmware
nrfutil sdk-manager toolchain launch --ncs-version v3.4.3 -- west flash -d ~/build-antuna-bringup   # add --recover for a new module: it ships locked
# the bench firmware on the rev A board, twelve keys sending the codes in the bench design:
nrfutil sdk-manager toolchain launch --ncs-version v3.4.3 -- west build -b antuna_remote/nrf54l10/cpuapp <repo>/firmware/bench -d ~/build-antuna-remote -- -DBOARD_ROOT=<repo>/firmware
```

`firmware/bringup` is the first program for a new board: the debug light
blinks once a second, the status light is on while a key is held, and
each key is logged by name on TP3 and over the cable (RTT). Add
`-DEXTRA_CONF_FILE=crystal.conf` to run from the 32.768 kHz crystal.

The kit's log and the `hid` shell are on its second serial port at
115200 baud. `hid` alone lists the commands.

Run `scripts/setup.sh` once per clone. It points git at `scripts/githooks`
(commit lint, no commits on main, fast checks before each push).

## Layout

- `openspec/` specs and changes, as in the app repo.
- `hardware/pcb/` the KiCad project (`antuna-remote/`) and the repo-local
  library (`lib/`) of parts checked against their datasheets. KiCad files
  are text and are reviewed as diffs. Fabrication outputs (Gerbers, drill, BOM, placement) are built
  by `kicad-cli`, never committed by hand.
- `hardware/enclosure/` the enclosure as code. STEP, STL and 3MF are build
  outputs.
- `firmware/` the remote's firmware.
- `tools/` bench helpers that never ship.
- `docs/research/` research reports behind decisions, with their sources.
- `docs/datasheets/` the manifest of every vendor document the design
  relies on (source, revision, sha256). The PDFs stay local in `files/`.
- The `renders` branch holds a PNG of the schematic, board and enclosure
  for every main and pull request commit, made by `.github/workflows/renders.yml`.
  It shares no history with main. Never commit to it by hand.
- `docs/renders/` the same images for the commit you are on, committed, so
  every commit and tag carries pictures of its own hardware. CI and the
  pre-push hook fail when a source changed and the images did not
  (`scripts/update-renders.sh --check`).
- `docs/bench/` bench test logs: what was measured on real hardware, with
  the board revision, date, tvOS version and the requirements it covers.

## How we work

- **Specs and changes are OpenSpec.** `openspec/specs/<capability>/spec.md`
  says what the remote does today, with WHEN/THEN scenarios a person holding
  the remote, or a bench test, can observe. New work is a change in
  `openspec/changes/<name>/` with `proposal.md`, delta specs, `design.md`
  and `tasks.md`. Start with `/opsx:propose` (or `/opsx:explore`), build
  with `/opsx:apply`, check with `/opsx:verify`, fold in with
  `/opsx:archive` in the last PR. No schematic, layout, enclosure or
  firmware work without a change.
- **Decisions live in design.md.** Parts, the radio module, the battery,
  the fab and its rules, the link to Apple TV: each is decided in a
  change's `design.md` with the options considered. Parts carry the
  manufacturer part number, a datasheet link and one alternate. Each
  datasheet the design reads gets a row in `docs/datasheets/manifest.tsv`.
- **One placement source.** Button, LED and connector positions come from
  the PCB. The enclosure reads them from the `kicad-cli` placement export
  and never copies coordinates by hand.
- **Prove before you route.** Anything about Apple TV behavior is proven on
  a dev board and logged in `docs/bench/` before a PCB depends on it.
- **The app side is the app repo's.** When a key needs new behavior in
  Antuna, that is a change in the antenna repo. A change here names it in
  its proposal's Impact and cites app requirements as
  `antenna:<capability>/<requirement-slug>`.
- **Tests and bench logs cite requirements** as
  `<capability>/<requirement-slug>`. `scripts/check-spec-refs.sh` fails CI
  when a cited requirement does not exist.
- **Everything ends in a PR.** Never commit on main or push to main. Hooks
  refuse both.
- **Conventional Commits**, enforced by the commit-msg hook and in CI.
  Scopes: pcb, enclosure, firmware, spec, ci, build, docs.
- **No AI slop.** Every doc, spec, change, commit message and PR body goes
  through the `no-ai-slop` skill.
- Conventions: `docs/conventions.md`.

## Hard constraints

- Works with an unmodified Apple TV 4K on tvOS 26 or later. No dongle, no
  receiver box, no app on the TV other than Antuna.
- One standard link: Bluetooth LE HID over GATT. No infrared, no MFi
  claims, no Apple trademarks, no Siri Remote look-alike.
- A button press acts once on the Apple TV.
- The radio is a pre-certified module with the vendor's reference antenna
  layout and keep-out. No custom RF design.
- Every key sends a code that tvOS handles or that an Antuna spec names.
  A key with no defined behavior does not ship.
- Apple-style key set: no number pad. Channels change with up and down,
  the way Antuna already does on a Siri Remote swipe.
- The remote holds no secrets and stores no viewing data.
