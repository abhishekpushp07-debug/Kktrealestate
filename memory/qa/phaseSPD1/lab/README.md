# SPD1 speed meter (lab)

- `spd1_meter.py`: one private mongod per arm (0.5 GB cache), the same ids on both arms, interleaved rounds, warm-up dropped, Server-Timing split (DB / Python / queue), loop-lag sampling, optional `--pyspy` / `--mprof`.
- `spd1_prep.sh`: starts each release once on its own copy of the volume data and archives that started copy (the "dump").

## RULE: equal start states (binding for every future speed meter)

**Pre-start both arms on dumps.** Run `spd1_prep.sh` for each arm's code, then meter on those started dumps. Never let one arm do a version-bump start inside a measured run.

Why: A/A aa7 used identical 12.2.3 code on both arms, with one arm pre-started and one doing a version-bump start. It moved single screens by up to ±11 points (booking detail +11.0, grid −6.3). That is more than the Q-1698 limit.

Other rules:
- Keep sign-in out of the timed window, unless the run is the signer meter.
- Run an A/A first and report its band per screen. Q-1697 wants < 5. On aa5, booking detail reached ±5.7.
- Run one heavy job at a time, with memwatch on.
