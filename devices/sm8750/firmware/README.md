# Firmware — AYN Odin 3 / KONKR PF Elite (SM8750 family)

**This directory is a SOURCE TREE, not an install step.** Nothing here is copied into the image
any more: the blobs it holds are staged by `scripts/build-packages.sh` into the package
**`pocknix-firmware-sm8750`** (`devices/sm8750/packages/pocknix-firmware-sm8750/`), which
`build-image.sh` installs from the localrepo like any other package. Read that package's
`PKGBUILD`/`README.md` for the mechanism; this file is about *which* blobs and *why*.

Three source roots feed it, searched in this order by `build-packages.sh`:

| # | root | what it is |
|---|---|---|
| 1 | `devices/sm8750/firmware/` (this dir) | **committed** — the small blobs (`adsp_dtb.mbn`, `soccp.mbn`, `aw883xx_acf.bin`). |
| 2 | `vendor/calvos-firmware/` | **gitignored**, `tools/fetch-firmware.sh` — the two big ADSP `.mbn` (42 MB), downloaded from our R2 and **verified by sha256**. Pinned set `20261127`. |
| 3 | `vendor/rocknix-extra-firmware/SM8750/` | **gitignored**, `make sync` only — ROCKNIX/extra-firmware pinned to `30c56e2f34af37fe372166b739d6ab277f5155b5`. Everything upstream linux-firmware does not have. |

`./paths` in the package is the manifest (37 entries) and the union of the roots.

## `qcom/sm8750/adsp.mbn` + `qcom/sm8750/adsp_dtb.mbn` — the charger pair (committed here)

The ADSP **charger** firmware. The Odin 3 DTS
(`kernel/sm8750/dts/qcom/cq8725s-ayn-odin3.dts`) sets
`firmware-name = "qcom/sm8750/adsp.mbn"` — the **bare** path, *not* `ayn/odin3/`. (The CDSP node
right below it names `qcom/sm8750/cdsp.mbn` but has `status = "disabled"`, and the speaker amp
nodes name `qcom/sm8750/ayn/odin3/aw883xx_acf.bin`; `cq8725s-ayn-common.dtsi` adds
`qcom/sm8750/gen80000_zap.mbn` for the ZAP. Earlier revisions of this file claimed the DTS read
`ayn/odin3/adsp.mbn` — it does not.)

`adsp_dtb.mbn` carries the **battery-authentication config**
(`batt_auth_cfg`, `batt-auth-public-key`, `batt-unauth-charging-action`, `en-batt-auth`). The
blob linux-firmware/ROCKNIX ships lacks it, so the ADSP charger firmware cannot authenticate the
battery, falls into **TEST MODE (state 9)** and the battery never charges under Linux. Diagnostics
in `pocknix-odin3-support/BATTERY-ISSUE.md`; the fix itself is upstream's issue
`armada-os/armada#402` (we reported it) and `docs/FIRMWARE-ISSUE.md`.

| file | size | md5 |
|---|---|---|
| `adsp.mbn` | 21907848 | `6cfcbbb80b956ddad76950c038ea1a3e` |
| `adsp_dtb.mbn` | 167736 | `d88d7ecbba78ecacb13adcc7bcbe131d` |

These are the blobs ArmadaOS installs at the same bare paths (its own DTS also reads the bare
`qcom/sm8750/adsp.mbn`); that is where they came from and why they are byte-for-byte what they
are. Verified on-device: `battery status=Charging`, `qcom-battmgr-usb online=1`, `ucsi 3A`, and
the charger-firmware ulog stopped reporting "Test mode".

### Why the big blobs are downloaded, not committed

The pair is **42 MB** (`adsp.mbn` 21.907.848 B for the Odin 3 and 21.875.080 B for the Portal) and
no upstream source produces it: ROCKNIX/extra-firmware's copies are *different* binaries (its
`qcom/sm8750/ayn/odin3/adsp.mbn` is 21.891.464 B / md5 `f82212a2…`, and its `adsp_dtb.mbn` is md5
`6f4c2eca…`). So we host our own pinned copy on R2:

- Public base: `https://pub-fd47305874674bf597b27eb7f880e73b.r2.dev/firmware/sm8750/20261127/`
- Fetched by `tools/fetch-firmware.sh` into `vendor/calvos-firmware/` (sha256 checked; skipped when
  already present and valid). `tools/sync-to-os.sh` calls it; the build dies with a clear message
  if the files are missing.
- Origin: the blobs ArmadaOS installs at the same bare paths (its DTS also reads
  `qcom/sm8750/adsp.mbn`); that is why they are byte-for-byte what they are.
- Mirrors: keep a copy off-device (`/flash` backups) and re-upload with a new pinned directory if
  Armada ever ships a new pair; update the hashes in `tools/fetch-firmware.sh` in the same commit.

| file | size | sha256 |
|---|---|---|
| `qcom/sm8750/adsp.mbn` | 21907848 | `d5fabba5720f0ddb851ae875e185bf6b89b128bc7f17b426c2dd63545f6b054a` |
| `qcom/sm8750/ayn/odin3portal/adsp.mbn` | 21875080 | `67439236b296614ca64212a7a8d6d5bdffdd62cdb54a77877a7f695c8316b8af` |

(the smaller `adsp_dtb.mbn` stays committed: 163 KB, same auth config, and it is the file whose
tests in BATTERY-ISSUE.md pin the behaviour.)

### Why `qcom/sm8750/ayn/` is gitignored

`.gitignore` has `/devices/sm8750/firmware/qcom/sm8750/ayn/`. What is physically in that
subdirectory are leftovers from the wrong DTS-path guess above: copies byte-identical (same md5)
to the committed pair. **The DTS does not read them for the ADSP** — it reads
`ayn/odin3/` only for `aw883xx_acf.bin`, which the package stages from `vendor/`. So the rule
stays: keeping them would duplicate 22 MB in git for nothing.

## Why the package installs to `updates/`

Every blob goes to `/usr/lib/firmware/updates/<path>`, not `/usr/lib/firmware/<path>`.
`fw_path[]` in `drivers/base/firmware_loader/main.c` searches

```
fw_path_para, "/lib/firmware/updates/" UTS_RELEASE, "/lib/firmware/updates",
"/lib/firmware/" UTS_RELEASE, "/lib/firmware"
```

so `updates/` **wins** — and, more importantly, no other package owns it. Upstream
linux-firmware *does* ship bare `qcom/sm8750/{adsp,adsp_dtb,cdsp,cdsp_dtb,gen80000_zap}.mbn`
and their `.jsn` (verified 03/10/2026 at
`git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/tree/qcom/sm8750`), and
ALARM's `linux-firmware-qcom` (in `config/packages/base.list`) lays them down at exactly those
bare paths. An override written onto the bare path is therefore silently reverted to stock by
any `linux-firmware-qcom` transaction — and stock `adsp_dtb.mbn` carries no battery-auth config,
so the charger drops back into TEST MODE with no error anywhere. Same trap
`pocknix-firmware-sm8550` exists for.

## What comes from `vendor/rocknix-extra-firmware/SM8750/`

`make sync` clones it pinned; `vendor/` is gitignored so no blob enters the repo.

| path (relative to `/usr/lib/firmware/`) | purpose |
|---|---|
| `ath12k/WCN7860/hw2.0/` (amss.bin, aux_ucode.bin, bdwlan.elf, board-2.bin, m3.bin, qdss.cfg, regdb.bin) | WiFi — ath12k WCN7860 hw2.0, the Odin 3's chip. linux-firmware only ships WCN7850, so without this the probe times out (`-110`) and there is no `wlan0` |
| `qcom/sm8750/ayn/odin3/{adspr,adsps,adspua,adspuo,cdspr,battmgr}.jsn` | ADSP/CDSP service configs (the DTS is read per service) |
| `qcom/sm8750/ayn/odin3/aw883xx_acf.bin` | AW88261 speaker-amp calibration |
| `qcom/sm8750/ayn/odin3/{cdsp,cdsp_dtb}.mbn` | CDSP (node currently `disabled` in the DTS) |
| `qcom/sm8750/konkr/pfe/**` | the same set for the KONKR Pocket FIT Elite |
| `qcom/sm8750/SM8750-{AYN,KONKR}-tplg.bin` | ASoC DSP topologies — without them no sound card is created |
| `qca/gngbtfw20.mbn`, `qca/gngbtnv20.bin` | Bluetooth |
| `qcom/vpu/vpu35_p4.mbn` | VPU |

## Caveat: `-Syu` on the device (do not flip it silently)

`devices/sm8750/profile.conf` sets `POCKNIX_SHIP_SOC_REPO=1`: our `sm8750` repo is published
 on R2, so the image ships the `[pocknix]` stanza and a device fetches new package versions
 with plain `pacman -Syu`. (Historically `0` while sm8750 was unpublished; flipped
 09-oct-2026 once the repo + key were live.)

## Guard rails

* `build-packages.sh` `die`s if a `./paths` entry exists in none of the source roots, naming
  `make sync`; `make packages` then prints the "STALE ARTIFACT WILL SHIP" summary rather than
  quietly reusing an old `.pkg.tar`.
* `build-image.sh` `install_local_packages()` checks the package is installed **and** that
  `qcom/sm8750/adsp_dtb.mbn` and `ath12k/WCN7860/hw2.0/amss.bin` exist under
  `/usr/lib/firmware/updates/`, and dies naming the fix otherwise.

## 12/12/2026 — Portal firmware: Android set probed, reverted

The Portal's Android 15 blobs (`adsp.mbn`, `adsp_dtb.mbn`, `aw883xx_acf.bin`, all from
`eng.Odin3P.20261202`) were tried in Linux and **do not boot**: the ADSP got

```
qcom_q6v5_pas 6800000.remoteproc: error -22 initializing firmware .../ayn/odin3portal/adsp_dtb.mbn
remoteproc remoteproc1: Failed to load program segments: -22
```

so ADSP stayed offline: no sound card and no battery/charger. The previous working Portal
set was restored from the pre-update btrfs snapshot (and is what the package ships now):

| file | size | sha256 |
|---|---|---|
| `ayn/odin3portal/adsp.mbn` | 21.875.080 | `67439236b296614ca64212a7a8d6d5bdffdd62cdb54a77877a7f695c8316b8af` |
| `ayn/odin3portal/adsp_dtb.mbn` | 167.736 | `72af3f7054c93b158381a37f91ef24689ffd5b505d2649770b58f4be272bb624` |
| `ayn/odin3portal/aw883xx_acf.bin` | 144.920 | `252428872f6faf5e555ec3c6a6fae7b609773dcac04a438f135ac9be0aa381f9` |
| `ayn/odin3portal/soccp.mbn` | 565.192 | `9d34942b304045fc872b79baaec9b41876eefce528d7d2d33ed1983b6b2be8bb` |

The Android blobs stay only in `/home/fransis/odin3-portal-android-dump` as reference;
**do not install them on Linux**. `adsp.mbn` remains committed now because it is the matched
Portal set, not the vendor duplicate.

**CDSP:** the Android dump has no `cdsp`/`cdsp_dtb` firmware under `/vendor/firmware`
(the Portal DTS node is still `disabled`). The only CDSP blob in the package is the
Odin 3 one at `ayn/odin3/{cdsp,cdsp_dtb}.mbn`; Portal CDSP/NPU remains pending.

The full, unmodified Android extraction (vendor, odm, firmware, modules, HALs, ACDB,
display calibration, bootanimation) lives outside git in
`/home/fransis/odin3-portal-android-dump` on the PC/laptop, with `SHA256SUMS`.
