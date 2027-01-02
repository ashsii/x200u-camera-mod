# x200u-camera-mod: work log

A temporary modification of the stock vivo camera on the X200 Ultra. This file records what the mod does, how to use it, what has been tested and what is still open. Keep it current (see [AGENTS.md](AGENTS.md)).

**Last updated:** 2027-01-02, 10:50 AEDT

**State:**

- **On the phone:** the installed mod, unchanged (31 files, app 898c541c). The trial files are no longer mounted. My test recordings are deleted and the camera settings are put back.
- **Work in progress (goal 27):** all 4:3 video at the 4K setting as 4032x3024, cropped and never scaled. Photo modes must not change. The files are built and final, **not installed**. In the trial all rear lenses and the front were exactly 1:1, LOG on and off. See [4032x3024 video at 1:1](#4032x3024-video-at-11) and [the tests](#4032x3024-video-at-11-trial-2027-01-02-0224-to-0433).
- **Open fault:** the first front LOG clip at 30 fps after a switch to the front missed up to 9 frames in 3 of 5 tries. The detailed driver log was on, which may be the cause. To be repeated without it.
- **Not tested yet with the final files:** photos, autofocus, front at 1080p and with a photo while recording.
- **Waiting for:** the phone is locked since 10:44, the remaining tests need it unlocked.

## Contents

1. [How to read this log](#how-to-read-this-log)
2. [Goals](#goals)
3. [Turning it on and off](#turning-it-on-and-off)
4. [What works](#what-works)
5. [Limits](#limits)
6. [Open work](#open-work): to do, not tested, later, done
7. [How it works](#how-it-works): only what is in the mod now
   - [Files that are replaced](#files-that-are-replaced)
   - [Sensor and exposure](#sensor-and-exposure)
   - [Pro photo](#pro-photo)
   - [Pro video](#pro-video)
   - [Modes and switching](#modes-and-switching)
   - [Front camera](#front-camera)
8. [Tried and not used](#tried-and-not-used): experiments and removed parts
9. [Rules for working on the phone](#rules-for-working-on-the-phone)
10. [Building and testing](#building-and-testing)
11. [Test results](#test-results)
12. [History](#history)
13. [App builds](#app-builds)
14. [The user's app settings](#the-users-app-settings)

## How to read this log

**Terms**

| Term | Meaning |
|---|---|
| stock | the phone without the mod |
| 14, 35, 85 mm | the ultrawide, main and tele lens on the rear |
| DCG | dual conversion gain: the sensor reads each pixel at two gains and merges them. The result has 14 bits instead of 10, which adds four stops of highlight range |
| sensor mode | the number of a readout in vivo's sensor file, for example mode 31 on 14 mm. See [Sensor modes](#sensor-modes) |
| open gate | video that uses the full 4:3 sensor area |
| RAW | since 2026-12-26, 19:00: only a DNG. In entries and tests before that, "RAW" means today's RAW+JPG |
| crash record | a file `tombstone_NN` in `/data/tombstones`. The phone keeps 32, older ones are overwritten |
| e043472d and the like | the start of a file's SHA-256. All builds of the app are in [App builds](#app-builds) |

**Form**

- Times are AEDT. Dates are written 2026-12-27, 03:34. Test results and history are sorted newest first.
- Each feature under "How it works" starts with its goal, code, setting and tests.
- Each test starts with the build, the conditions and the crash records, and ends with what was not tested. If one of them is missing, it was not noted at the time.

## Goals

What the user asked for, in order. "Not noted" means that the log has no time for it.

| # | Goal | Asked | State |
|---|---|---|---|
| 1 | Patch the stock camera app with a temporary mount. A reboot restoring stock is fine. | not noted | done, [Turning it on and off](#turning-it-on-and-off) |
| 2 | Open gate (full 4:3) video in the stock app. | not noted | done in Pro video, [What works](#functions) |
| 3 | Name the mod **x200u-camera-mod** and keep all its files in this folder. | not noted, new name see goal 11 | done |
| 4 | All of Pro mode, photo and video, uses 14-bit DCG in 4:3, up to 60 fps at raw sensor resolution and for every RAW photo format. SuperRAW is disabled. | not noted | done, [Sensor modes](#sensor-modes). High Resolution is different, see goal 8 |
| 5 | Keep this file detailed and up to date. | 2026-12-25, 15:58 | ongoing |
| 6 | In LOG: a separate setting to turn off each noise reduction step, one for sharpening, one for distortion correction and one for vignette correction. | not noted, built from 2026-12-25, 21:16 | done, [switches](#image-processing-switches-in-log) |
| 7 | In Pro video: separate switches for optical and digital stabilisation. Digital needs optical, so turning optical off also turns digital off. Both on is the same as stock with Video stabilization on. | not noted, built from 2026-12-26, 04:06 | done, [stabilisation](#optical-and-digital-stabilisation) |
| 8 | High Resolution in Pro photo with RAW saves a real 50 MP DNG on each lens, from one single shot. Before that the user had asked for as many bits as possible, which only worked by merging two shots. A 12.5 MP DNG in High Resolution was rejected too: for normal resolution they turn High Resolution off. | 2026-12-26, 17:30: "Remove the shot merge feature and revert it to single shots." | done, [High Resolution](#high-resolution) |
| 9 | In Pro photo the flash can be used with RAW. | 2026-12-26, 04:51 to 04:54 | done, [Flash with RAW](#flash-with-raw) |
| 10 | All modes except Pro are off, and the mode bar is hidden. | 2026-12-26, 16:45 | done, [Only Pro mode](#only-pro-mode) |
| 11 | The mod, its folder and all internal names are x200u-camera-mod. | 2026-12-26, 17:36 | done |
| 12 | In Pro photo the old format "RAW", which saves a DNG and a JPG, is called **RAW+JPG**. A new format **RAW** saves only the DNG. | 2026-12-26, about 19:00 | done, [RAW+JPG and RAW](#rawjpg-and-raw) |
| 13 | A red border around the view while any video is recording, with a setting to turn it on or off. | 2026-12-26, about 20:00 | done, [Red border](#red-border-while-recording) |
| 14 | A front camera mode: a button in the zoom bar, left of 14 mm (0.6x). It works with LOG video, and with RAW photos with as many bits as possible. In photo and video it has a Flash mode that turns the screen white, with a white layer over the preview, but not the bar at the top, because the screen protector would lead that light into the lens. The front camera keeps its own exposure settings (EV, shutter, ISO, flash and so on), separate from the rear cameras and separate for photo and video. | 2026-12-26, about 21:50 | done, [Front camera](#front-camera). Flash mode was changed by goal 17 (off again after every switch) and goal 19 (only the strip with the status bar stays dark) |
| 15 | Open gate (full 4:3) video on the front camera too. | 2026-12-27, 00:07 | done up to 30 fps, [Open gate on the front](#open-gate-and-default-quality-on-the-front). The front sensor reads 4:3 (4080x3072) at up to 30 fps; at 50 and 60 fps it only offers 16:9 (3840x2160). The user agreed to 30 fps for now (02:48) |
| 16 | A separate setting for the front camera under "Default video quality". | 2026-12-27, 02:48 | done, [same section](#open-gate-and-default-quality-on-the-front) |
| 17 | The flash goes back to off at every switch between photo and video and between front and rear. | 2026-12-27, after 03:05 | done, [Flash off after every switch](#flash-off-after-every-switch) |
| 18 | A setting for photo mode: a tap on the flash button either opens vivo's menu with the flash options, or switches between "always on" and off with one tap. | 2026-12-27, with goal 17 | done, [One-tap flash](#one-tap-flash-in-photo-mode) |
| 19 | In Flash mode the white also covers the app's top bar and starts a few pixels below Android's status bar. The area below the picture is darker, about as bright as the picture under its white layer. | 2026-12-27, about 04:16 | done, [Flash mode](#flash-mode-on-the-front) |
| 20 | A settings page for sound: a level that is set there and locks the "Audio level" bar of Pro video, a switch for wind noise reduction, and a simple equalizer that changes the recorded sound and lowers the total volume by itself so that it cannot clip. The equalizer must not cost performance. Later: a level that follows how loud the surroundings are. | 2026-12-27, about 04:30 | done, [Audio page](#audio-page). The level that follows the surroundings is [for later](#on-hold-or-for-later) |
| 21 | RAW photos from the front camera must not be black in Lightroom. | 2027-01-01, with selfies from 2026-12-30 as the example | done, [Black front photos](#black-front-photos-in-lightroom) |
| 22 | The icon of the front camera must always have the same direction as the rest of the controls. | 2027-01-01, after 21:08 | done, [Faults fixed](#faults-fixed-on-the-front-camera) |
| 23 | In open gate video the controls around the picture must line up with the 4:3 picture, for example the recording time and the exposure settings after tapping record. | 2027-01-01, about 21:34 | done, by the layout of goal 24, [Layout of the 4:3 modes](#layout-of-the-43-modes) |
| 24 | In all open gate modes, photo and video: the picture closer to the top bar, and shutter speed, ISO and the other settings in the bottom bar, not on the picture. | 2027-01-01, about 21:50 | done, [Layout of the 4:3 modes](#layout-of-the-43-modes) |
| 25 | The flash of the back cameras always starts off, with a setting: always off first, or the behaviour as it was. Back cameras only, the front stays as it is. | 2027-01-01, about 21:45, corrected from front to back about 21:57 | done, [Back camera flash always starts off](#back-camera-flash-always-starts-off) |
| 26 | 85 mm at 60 fps in 4:3 must really reach 60 fps, steadily. A tiny bit less picture height is fine, 14 bits and quality must stay. | 2027-01-01, with the smaller height agreed on 2027-01-02, about 01:36 | done, [85 mm at 60 fps in 4:3](#85-mm-at-60-fps-in-43) |
| 27 | Save all 4:3 video as 4032x3024. Crop the picture a little on all sensors, always 1:1, never scaled up or down. Only the video modes, photo modes must not change. | 2027-01-02, about 02:05 | in progress |

## Turning it on and off

Phone: vivo X200 Ultra (PD2454), Android 17, build `PD2454C_A_17.2.13.3.W10`, camera app 13.0.55.17. The mod only accepts these exact versions: `mount.sh` checks every stock file's SHA-256 and refuses if one differs.

After a reboot the phone is stock. Load root (KernelSU) first, then run:

```sh
su -c "sh /data/adb/x200u-camera-mod/mount.sh on"      # turn on
su -c "sh /data/adb/x200u-camera-mod/mount.sh off"     # back to stock
su -c "sh /data/adb/x200u-camera-mod/mount.sh status"  # show each file
```

`on` and `off` restart the camera services, which takes about 12 seconds. Add `app`, `driver` or `audio` to switch only that part; `app` and `audio` only close the camera app.

## What works

### Formats of the rear cameras

14, 35 and 85 mm. The format menu in Pro photo shows RAW+JPG, RAW and JPG. SuperRAW is gone.

| Mode | Sensor readout | File |
|---|---|---|
| Pro photo, RAW+JPG | 14-bit 4:3 | 14-bit DNG, 4096x3072 (85 mm 4080x3072), plus JPG |
| Pro photo, RAW | 14-bit 4:3 | the same DNG, no JPG |
| Pro photo, JPG | 14-bit 4:3 | 4096x3072 JPG |
| Pro photo, High Resolution, RAW+JPG | one 50 MP 10-bit shot at every ISO (stock: up to ISO 500, 12.5 MP above) | 50 MP 10-bit DNG and 50 MP JPG, 8192x6144 (85 mm 8160x6144) |
| Pro photo, High Resolution, RAW | the same | the same DNG, no JPG |
| Pro photo, High Resolution, JPG | as stock: 50 MP up to ISO 500, 12.5 MP above | 50 MP JPG, enlarged above ISO 500 |
| Pro video, LOG off, 24 to 60 fps | 14-bit 4:3 | 4080x3072 (4K) or 1920x1440 (1080p), HEVC 8-bit |
| Pro video, LOG on, 24 to 60 fps | 14-bit 4:3 | same sizes, HEVC 10-bit |
| Pro video on 85 mm at 50 and 60 fps | 14-bit 4:3, 3024 of 3072 rows | same sizes, picture 0.4 % (LOG off) or 1.6 % (LOG on) tighter |
| Video, Frame set to Wide (Video mode is off since 2026-12-26, 17:00, so this can no longer be opened) | 10-bit, as stock | 4080x3072 or 1920x1440, 4:3 but cropped, see [Limits](#limits) |

### Formats of the front camera

| Mode | Sensor readout | File |
|---|---|---|
| Pro photo, RAW+JPG and RAW, up to ISO 500 | one 50 MP 10-bit shot, each 2x2 group summed | 12-bit DNG, 4080x3072, with RAW+JPG also a 12.5 MP JPG |
| Pro photo, RAW+JPG and RAW, above ISO 500 | 10-bit 4:3, 12.5 MP | 10-bit DNG, 4080x3072, with RAW+JPG also a 12.5 MP JPG |
| Pro photo, JPG | 10-bit 4:3, 12.5 MP | JPG |
| Pro photo, High Resolution, RAW+JPG and RAW | one 50 MP 10-bit shot | 10-bit DNG, 8160x6144, with RAW+JPG also a 50 MP JPG |
| Pro video, 24 to 30 fps, open gate | 10-bit 4:3 | 4080x3072 (4K) or 1920x1440 (1080p), HEVC 10-bit with LOG, 8-bit without |
| Pro video, 50 and 60 fps | 10-bit 16:9 | 3840x2160 (4K), HEVC 10-bit with LOG |

Clips recorded and read on the front:

- LOG at 4K 24, 30 and 60 fps and 1080p 25 fps; without LOG 1080p 25 fps in 4:3 and, before open gate, 4K 30 fps in 16:9.
- Not recorded: 50 fps, 1080p at 50 and 60 fps, 4K open gate without LOG, High Resolution with the format JPG.

### Bit depth of RAW photos per lens

Pro photo, always one single shot:

| Lens | High Resolution on | High Resolution off |
|---|---|---|
| 14 mm | 50 MP, 10-bit | 12.5 MP, 14-bit |
| 35 mm | 50 MP, 10-bit | 12.5 MP, 14-bit |
| 85 mm | 50 MP, 10-bit | 12.5 MP, 14-bit file with 13 bits of real data |
| Front | 50 MP, 10-bit | 12.5 MP, 12-bit up to ISO 500, 10-bit above |

85 mm is the only camera that could do more than 10 bits at 50 MP in one shot: 12-bit values, by summing its 200 MP readout ([details](#one-shot-with-12-bits-on-85-mm-the-200-mp-readout)). This is **not in the mod**, it was measured with the test program only.

### Functions

All settings are in Settings, Pro features, unless stated.

| Function | What it does | Setting |
|---|---|---|
| Open gate in Pro video | Covers 99 to 101 % of the width and height of a 4:3 photo on the three rear lenses, with LOG on or off (LOG on 85 mm was not measured). Stock Pro video covers 75 % of the height. The front camera records open gate at 24, 25 and 30 fps; its share of a photo was not measured | always on |
| [Only Pro](#only-pro-mode) | Since 2026-12-26, 17:00 Pro photo and Pro video are the only modes. When another app asks the camera for a photo or video, vivo's normal modes still appear, because Pro cannot hand a picture back | always on |
| [Layout](#layout-of-the-43-modes) | In all 4:3 modes the picture starts right below the top bar, and the exposure settings, dials and zoom bar stand below the picture, not on it | always on |
| [Front camera](#front-camera) | Button left of 0.6 in the zoom bar. EV, shutter, ISO, focus, white balance, metering, LOG and flash are separate from the rear cameras and separate for photo and video | own line under "Default video quality" |
| [Flash with RAW](#flash-with-raw) | The flash works with RAW in Pro photo | always on |
| [Flash off after every switch](#flash-off-after-every-switch) | Every switch between photo and video or between front and rear turns the flash off | always on |
| [Back camera flash always starts off](#back-camera-flash-always-starts-off) | The rear flash also goes off each time the camera is left or started, in photo and video | "Back camera flash always starts off", on by default |
| [One-tap flash](#one-tap-flash-in-photo-mode) | On the rear in Pro photo the flash button switches the steady light with one tap, instead of opening vivo's menu | "One-tap flash in photo mode", off by default |
| [Flash mode](#flash-mode-on-the-front) | On the front camera the flash button switches a light screen at full brightness, dark only in the strip with the status bar | the flash button |
| [Red border](#red-border-while-recording) | While any video records, a red border runs around the picture on the screen. It is not in the video | "Red border while recording", on by default |
| [Audio page](#audio-page) | Sound in Pro video, rear and front: sets and locks the recording level, switches wind noise reduction off, and has an equalizer with five bands that lowers the total volume by itself. A change counts from the next recording | page "Audio", all as stock by default |
| [Stabilisation](#optical-and-digital-stabilisation) | Optical and digital stabilisation in Pro video can be switched separately | "Optical stabilization" (on by default) and "Digital stabilization" (vivo's own setting) |
| [Processing in LOG](#image-processing-switches-in-log) | Seven processing steps in LOG can be switched off | one switch per step, all steps on by default |

## Limits

**General**

- **8K, 120 and 240 fps** have no 14-bit sensor mode. They stay as stock.
- **Teleconverter mode** stays 10-bit. Not tested.
- **High ISO:** the sensor's gain tops out at ISO 800 in the 14-bit modes. Above that the extra brightness is applied in processing, as vivo does for LOG. DNG files shot above ISO 800 therefore look darker than stock DNGs until exposure is raised in the editor.
- **EV readout:** with manual ISO above 800 the on-screen EV reads too high (+1.8 where stock shows -2.2 at ISO 12800). At ISO 160 it is the same as stock.

**Photo**

- **High Resolution** DNGs have 10 bits, because one 50 MP shot has no more in these sensors. One shot with 14 bits is what High Resolution off gives, at 12.5 MP. For the ways to more bits that were tried see [50 MP with more than 10 bits](#50-mp-with-more-than-10-bits).
- **Default resolution DNGs open about 4 stops darker** than their JPG in an editor, because the 14 bits hold four more stops of highlights. High Resolution DNGs have 10 bits and open as on stock.
- **85 mm RAW** only uses even code values, so it is effectively 13-bit. The DCG guide found the same with its own capture app, so it is how the Samsung HP9 sensor delivers this mode.
- **Near darkness:** the strong green tint of previews and JPGs is fixed (2026-12-26, see [Black level](#black-level)). What is left at ISO 12800 and 1/1000 s: the darkest parts (about 0.2 % brightness) are bluer than in High Resolution, visible on 14 mm and weaker on 35 mm. More correction there would take blue away from the middle tones. At 1/60 s and 1/33 s the colours match. DNG files never had the tint, their black level is right to 0.5 code of 16,383.

**Video**

- **LOG at 4K60** can drop frames (clips of 30 s on 35 mm, 2026-12-25). LOG at 1080p60 and 4K30, and 4K60 with LOG off, drop none.

  | LOG at 4K60 | Dropped in 30 s |
  |---|---|
  | without stabilisation | 15 |
  | without stabilisation, higher minimum CPU and GPU clocks | 5, so processing time is a limit |
  | with stabilisation, 22:10, all processing on | 0. The reason for the difference is not known |
  | with stabilisation, 22:10, all processing off | 1 |
  | stock | 0, but its frame is a third smaller |

- **85 mm at 50 and 60 fps** reads 3024 of 3072 rows, because the sensor cannot reach 60 fps with all of them (59.38 at most). In LOG the picture is 1.6 % tighter on all sides together and the finest detail a little softer, see [85 mm at 60 fps in 4:3](#85-mm-at-60-fps-in-43).
- **LOG switches:** they act only in Pro video LOG. Distortion correction only exists with Digital stabilization on. "Noise reduction across frames" off alone gives a smoother picture, because the filter within frames gets stronger, so turn both off for real grain. The stock switch "Video noise reduction" stays greyed out in LOG and has no part in this.
- **LOG switches, not covered:** colour fringe correction and colour noise clean-up still run in LOG and have no switch.
- **Stabilisation switches:** "Optical stabilization" acts in Pro video only. "Digital stabilization" is vivo's own "Video stabilization" with a new name. On stock there is one switch for both, so optical is off whenever it is off.
- **Video "Wide" is not full open gate** (Video mode is switched off now). The file is 4:3, but it covers only about 60 % of the width and height of a photo, because the sensor reads 2632 of 3072 rows and stabilisation crops further. Stock 16:9 Video covers 70 % by 53 %. An attempt to use the full-height modes crashed the camera and was removed, see [Full height in Video "Wide"](#full-height-in-video-wide).

**Front camera**

- It works only in Pro photo and Pro video.
- The sensor has 10 bits and no DCG.
- Open gate is limited to 30 fps, 50 and 60 fps are 16:9.
- In LOG it has 2 stops less room for highlights than the rear, and in near darkness it is noisy, with purple in the darkest parts at high ISO.

**Sound**

- **Audio page:** Pro video only. The equalizer lowers the total volume by up to 19 dB (all bands at +12), so strong boosts make a quiet recording. It keeps the EQ itself from adding clipping, but sound that is too loud without the equalizer stays too loud. More in [Audio page](#audio-page).

## Open work

### To do

- [ ] **4032x3024 video at 1:1 on every lens** (goal 27, in progress). Built and final, see [4032x3024 video at 1:1](#4032x3024-video-at-11). Still to do, with the phone unlocked:
  - [ ] First front LOG clips at 30 fps after a switch, 5 times without the driver log. If frames are missing, the same with the installed version.
  - [ ] Front: 1080p, 24/25 fps with LOG off, photo while recording with LOG off.
  - [ ] Autofocus on the rear with LOG off and on the front.
  - [ ] Photos with the final front tuning file and the final `com.qti.feature2.gs.sm8750.so`. The comparison of 2027-01-02 was made before their last change.
  - [ ] Install: `driver/stage`, `deploy.sh app`, 33 files instead of 31. Then correct the tables of files, sensor modes, formats and image tuning in this log.
- [ ] **Pro video with LOG off on 35 mm is green in low light.** Found 2026-12-26, 18:45: green 2.00 times the mean of red and blue at 1/1000 s, ISO 12800, 4K60; 14 mm is neutral, 1.03. Cause most likely the same as for [photos](#black-level): `tune_patcher.py` lets it use the tuning of stock mode 10, whose black level rises to 1032, but the 14-bit readout stays at 1024. Not fixed, because it needs another way than for photos. 30 fps, 85 mm and stock not measured.
- [ ] **LOG at 4K60: avoid the dropped frames.** Find out why the clips with stabilisation on 2026-12-25, 22:10 hardly dropped any. Not started.
- [ ] **Camera driver crash with Rawr open,** 2026-12-26, 04:03:11 (`tombstone_28`): null pointer in `com.qti.chi.override.so`, reached from `ChiFeature2RealTimeMCX::SubmitRequestHandler`. Both files are patched by the mod. Rawr had been open for about 35 s in 4096x3072 RAW. Rawr was opened again for 42 s at 04:10 and then left the same way, without a crash. Not known whether it also happens on stock.
- [ ] **EV readout:** check it in vivo's own LOG mode, to see whether stock has the same error.
- [ ] **Front camera in LOG:** black is 5 of 255 lower than on 35 mm (LUT off 19 against 24, LUT on 8 against 10).
- [ ] **Front camera, open gate:** measure how much of a photo the video covers.
- [ ] **Front camera, test script:** add the plain 12.5 MP case to `test_sort.c`, then remove `test_copy.py`.
- [ ] **Crash after "Restore defaults" on the front camera** (found 2027-01-01, 22:34 and 22:36). About 5 s after a switch from front to rear that follows "Restore defaults", vivo's timer for opening a camera fires and the app crashes: `NullPointerException` in `BaseZoomModelImpl.supportZoom`, no zoom range for the lens. 2 of 2 times when the app then stayed on the rear for 5 s. With the user's settings, without "Restore defaults", it did not crash (1 switch, 7.5 s on the rear). The same place as the earlier [crash at start](#faults-fixed-on-the-front-camera). No flash code in the stack. App log: `bitdepth/restore_front_crash.txt`.
- [ ] **Front screen light after "Restore defaults"** (found 2027-01-01, 22:34). On the front vivo's own light (a bright frame around an oval picture) is then on while the flash button says off, because vivo's front flash value is empty until the next switch.
- [ ] **Test scripts:** `go` and the filter of `ui` from [lab.sh](scripts/lab.sh) do not work after loading [front.sh](scripts/front.sh), because `hr.sh` has its own `ui` without a filter. `go` then taps the wrong place.
- [ ] **Audio page, small flaw:** the text of the row "Audio" sits 22 pixels further right than the rows around it.

- [ ] **85 mm autofocus in LOG got stuck once** (2027-01-02, 01:53, still with the old sensor files). After several taps in the dark the lens stayed near infinity and the phone reported "focused" on a blurred photo 40 cm away, with and without the light. After switching LOG off and on it focused normally. Not seen again, cause not searched.
- [ ] **`swapin` in [exp.sh](scripts/exp.sh) can empty a file of the mod.** When the copy to the phone fails, it still overwrites the file in `/data/adb/x200u-camera-mod`. This happened on 2027-01-01, 23:07 (put back at once, the camera never used the empty file). [hp9.sh](scripts/hp9.sh) checks the copy first.

### Not tested

- [ ] **85 mm at 60 fps** (goal 26): daylight, moving subjects and following focus, 1080p, other zoom levels, clips longer than 20 s.
- [ ] **Layout of the 4:3 modes** (goal 24): the phone really tilted, 240 fps, 1080p, 35 mm, histogram and waveform, interval shooting, bracketing.
- [ ] **Front RAW photos** (goal 21): daylight with automatic shutter.
- [ ] **Front camera:** daylight and bright highlights in LOG (the 2 stops of room are only calculated), 50 fps, 25 fps at 4K, a photo while recording, the phone held sideways, faces.
- [ ] **Direction of the front button** (goal 22): the phone really tilted, and the camera opened from the lock screen while the phone is locked. Tested only with a simulated tilt and the lock screen camera started while unlocked.
- [ ] **Flash mode:** light in the lens with a screen protector.
- [ ] **Back camera flash always starts off** (goal 25): screen off, leaving during a recording with the light on, the camera opened from the lock screen, "Turn on" from the menu.
- [ ] **Audio page:** real wind, loud sound, external microphones, the front camera against a front clip without equalizer.
- [ ] **High Resolution:** hand-held photos, daylight, burst, bracketing, interval shooting, teleconverter.
- [ ] **Format RAW:** the camera opened from the lock screen, the telephoto extender, a full memory, bracketing and interval shooting in High Resolution.
- [ ] **Red border:** 85 mm, 24 to 50 fps, 8K, 120 and 240 fps, a phone call or full memory ending a recording, the front camera in the video window of another app.
- [ ] **LOG switches:** stabilisation on 35 and 85 mm with distortion correction off (geometry only measured on 14 mm), picture stability while walking with distortion correction off, single switches on 35 and 85 mm (only all on and all off).
- [ ] **Optical stabilisation:** handheld clips.
- [ ] **Other use:** the telephoto extender, other camera apps, and a SuperRAW setting saved before the mod was installed. The RAWR app took photos at 19:40 (2026-12-25) with the mod mounted, nothing more was checked.

### On hold or for later

- [ ] **Zoom across lenses while recording in LOG** (the user asked on 2027-01-01 whether it is possible, not ordered yet). First step: a test build that uses the combined camera in LOG, at 1080p30 or 4K30, and a look at whether the driver gives a right LOG picture or crashes. Then the change of lens while recording, dropped frames, colour and brightness on both sides of the change, stabilisation, 60 fps. See [Zoom and lenses in Pro video](#zoom-and-lenses-in-pro-video-stock).
- [ ] **A level that follows how loud the surroundings are** (asked for on 2026-12-27, goal 20). Not started. Stock has no automatic gain, see [Audio level in video](#audio-level-in-video-stock).
- [ ] **Full-height open gate in Video "Wide".** On hold, Video mode is switched off. The next step would be to find which driver pipeline fails when video HDR is off. A smaller step: turn standard stabilisation off in Wide, which should raise the coverage from about 60 % to at most 86 % (2632 of 3072 rows). Untested idea: in `EisAddition.isBackNormalEisOn`, swap the string `pref_fish_eye_status` for `pref_video_film_format`. What was tried: [Full height in Video "Wide"](#full-height-in-video-wide).
- [ ] **High Resolution on 85 mm with 12-bit values.** Possible, not asked for: one 200 MP shot summed to 50 MP, see [the measurements](#one-shot-with-12-bits-on-85-mm-the-200-mp-readout).

### Done

- [x] Controls line up with the 4:3 picture in open gate video, picture up and settings below it in all 4:3 modes (goals 23 and 24).
- [x] LOG switches (goal 6).
- [x] Separate switch for optical stabilisation in Pro video (goal 7).
- [x] High Resolution: real 50 MP DNG on all three lenses at every ISO (goal 8, first part).
- [x] High Resolution: the two-frame merge to 14 bits was built, then removed on 2026-12-26 at the user's request (goal 8).
- [x] Dark flash when switching lenses in High Resolution RAW (reported by the user on 2026-12-26). It came from the merge, which is gone.
- [x] Flash with RAW in Pro photo (goal 9).
- [x] Only Pro mode, mode bar hidden (goal 10).
- [x] "Restore defaults" resets the seven LOG switches and optical stabilisation, and stays in Pro (2026-12-26, 17:03).
- [x] Green picture in low light at default resolution (reported by the user on 2026-12-26), see [Black level](#black-level).
- [x] Formats RAW+JPG, RAW (only the DNG) and JPG in Pro photo (goal 12).
- [x] Red border while recording, with a switch (goal 13).
- [x] Front camera in Pro photo and Pro video (goal 14).
- [x] Open gate on the front camera, 24 to 30 fps (goal 15). 60 fps open gate is not possible, the sensor has no such mode.
- [x] Separate default video quality for the front camera (goal 16).
- [x] Flash back to off when switching mode or camera (goal 17).
- [x] Setting for the flash button in Pro photo: menu or one tap (goal 18). "Restore defaults" turns it off (tested 2027-01-01).
- [x] Back camera flash always starts off, with a switch (goal 25).
- [x] Flash mode: white over the top bar up to just below the status bar, and a darker area around the picture (goal 19).
- [x] Page "Audio": locked level, wind noise reduction, equalizer with automatic total volume (goal 20).
- [x] 85 mm at real 60 fps in 4:3 (goal 26).
- [x] Front RAW photos black in Lightroom (goal 21).
- [x] Front camera button in the same direction as the other controls (goal 22).

## How it works

Only what is in the mod now. Experiments and removed parts are in [Tried and not used](#tried-and-not-used).

### Files that are replaced

31 files are covered by bind mounts, 30 of them since 2026-12-27, 03:17, the sound file since 04:43. Nothing is written to the system or vendor partitions. The list with checksums is [targets.txt](targets.txt).

| File | Change | Made by |
|---|---|---|
| **App** | | |
| `VivoCamera.apk` | Open gate sizes, 4:3 sizes in Pro video, SuperRAW removed, LOG processing switches, optical stabilisation switch, flash with RAW, formats RAW+JPG and RAW, red border while recording, only Pro mode, front camera with Flash mode and its own default video quality, flash off after a switch, one-tap flash, back camera flash always starts off, page "Audio", right brightness field in front DNGs, picture up and controls below it in the 4:3 modes | [patch.py](patch.py), [app/build.sh](app/build.sh), [Pro.java](app/src/x200ucameramod/Pro.java), [Raw.java](app/src/x200ucameramod/Raw.java), [Border.java](app/src/x200ucameramod/Border.java), [Iq.java](app/src/x200ucameramod/Iq.java), [Modes.java](app/src/x200ucameramod/Modes.java), [Front.java](app/src/x200ucameramod/Front.java), [Gate.java](app/src/x200ucameramod/Gate.java), [Flash.java](app/src/x200ucameramod/Flash.java), [Audio.java](app/src/x200ucameramod/Audio.java), [AudioPage.java](app/src/x200ucameramod/AudioPage.java) |
| **14-bit modes** | | |
| `com.qti.sensormodule.*.bin` (5) | 14-bit modes made full 4:3 (85 mm at 50/60 fps: 3024 rows), plus the added copies with normal gain limits | [sensor_43.py](driver/sensor_43.py), then [plain_modes.py](driver/plain_modes.py) |
| `PD2454.json` | Pro photo and Pro video choose the added modes. High Resolution keeps the stock mode on all lenses. The front camera keeps vivo's 10-bit modes | [patch_selector.py](selector/patch_selector.py) |
| `com.qti.sensor.*.so` (3) | Correct gain for the added modes | [gain_patcher.py](driver/gain_patcher.py) |
| `com.qti.tuned.pd2454_imx06c.bin`, `..._imx06c_wide.bin` | Right black level for the added 14-bit modes on 35 and 14 mm | [black_patcher.py](driver/black_patcher.py) |
| `com.qti.feature2.generic/rtmcx.sm8750.so` | Internal RAW stream is 16-bit when LOG is off | [raw16_patcher.py](driver/raw16_patcher.py) |
| `libvcf_platform.so` | Tells the photo engine that Pro RAW is 14-bit | [rawbits_patcher.py](driver/rawbits_patcher.py) |
| `libvcf_configure.so` | 4080-wide video uses the 3840 pipeline, so photos while recording work. Pro photo on the front camera uses vivo's front stream map | [qsol_patcher.py](driver/qsol_patcher.py) |
| `tuning_s5khp9sp_pdlib/vivohaf.so` | 85 mm autofocus tables extended to the added modes | [pdaf_patcher.py](driver/pdaf_patcher.py) |
| `com.qti.chi.override.so`, `com.qti.chiusecaseselector.so` | 14-bit RAW output port, from the RAWR DCG guide | [dcg14/](dcg14/) |
| **Pro photo** | | |
| `libvivo.vas.adapter.vcf.so` | High Resolution with RAW takes one 50 MP frame at every ISO. Front camera with RAW at default resolution: one 50 MP frame up to ISO 500 | [vas_patcher.py](driver/vas_patcher.py) |
| **Pro video** | | |
| `libcamxofehwl.so`, `libcamxhwlipedriver.so`, `libeis_process.so` | Steps that can be switched off in LOG | [iq_patcher.py](driver/iq_patcher.py) |
| `com.qti.feature2.gs.sm8750.so` | Pro video uses the image tuning of the matching stock mode | [tune_patcher.py](driver/tune_patcher.py) |
| **Front camera** | | |
| `com.qti.tuned.pd2454_s5kjn1.bin` | Front camera: image tuning for LOG added | [fronttune_patcher.py](driver/fronttune_patcher.py) |
| `com.qti.feature2.rtpostproc.sm8750.so`, and parts of `com.qti.chi.override.so`, `com.qti.feature2.gs.sm8750.so`, `com.qti.feature2.rtmcx.sm8750.so` | Front camera: vivo's LOG pipeline and its tuning also for a sensor without DCG | [frontlog_patcher.py](driver/frontlog_patcher.py) |
| `libvivo.vaf.algo.loglut.so`, `liblog_lut.so` | Front camera: the LOG curve is read at 1/4 of the RAW value | [loglut_patcher.py](driver/loglut_patcher.py) |
| `libvcf_features.so` | RAW photos from the front camera: unpacked for the DNG, 50 MP frames sorted into the normal colour pattern or summed to 12 bits | [driver/front/](driver/front/) |
| **Sound** | | |
| `ID7_AC16_CameraPro.txt` (sound of Pro video) | Wind noise reduction, equalizer and total volume as set on the page "Audio". Made on the phone from its own file, no copy of it is in this repository | [audio.sh](driver/audio/audio.sh) |

### Sensor and exposure

#### Sensor modes

| Lens | Sensor | vivo's 14-bit modes (30 / 60 fps) | Added copies (30 / 60 fps) |
|---|---|---|---|
| 14 mm | `imx06c_wide` | 10 / 5 | 31 / 32 |
| 35 mm | `imx06c` | 12 / 5 | 25 / 26 |
| 85 mm | `s5khp9sp` | 23 / 12 | 39 / 40 |

vivo tags its 14-bit modes as DCG. That tag makes the driver expect two exposures per frame, which stalls every session except LOG. The copies are the same readout without that tag. LOG keeps the original modes.

To see which mode is running: `dmesg | grep handle_res_info`. The added copies show `UPDATE 2PD`, LOG shows `DCG 2PD`, stock shows `NORMAL`.

#### 85 mm at 60 fps in 4:3

**Goal:** 26. **Code:** [sensor_43.py](driver/sensor_43.py). In use since 2027-01-02, 02:00. Applies to sensor modes 12 (LOG on) and 40 (LOG off), so to 50 and 60 fps. 24 to 30 fps and the other lenses keep 3072 rows.

**Why 60 fps did not work with all rows**

- In this mode the sensor does not make a row shorter than length 10400 (5.1917 µs). Smaller values act like 10400.
- After the picture it always waits about 172 rows. With 3072 rows that is 3244 rows or 16.842 ms, 59.38 fps. 60 fps needs 16.667 ms.
- The mod used row length 10560 until now: 17.090 ms, 58.5 fps.
- An earlier attempt used row length 10164 and frame length 3274. The sensor used 10400 instead, and the longer frame then took 17.060 ms, which is the 58.6 fps noted at the time.

**What it does now**

- 3024 rows: 24 rows less at the top and at the bottom, 1.6 % of the height. Row length 10400, frame length 3200, 756 rows of focus data.
- The shortest possible frame is then 16.593 ms (60.27 fps, calculated), so about 14 rows are left over at 60 fps. The user asked for this room.
- 4032x3024 is exactly 4:3, and the first row stays on the same step of the colour and focus pattern as in vivo's modes.
- The video stays 4080x3072. With LOG on the driver cuts the sides to match and enlarges by 1.0157 in both directions. With LOG off the picture was already scaled and gets only 0.4 % tighter.
- The enlargement in LOG takes 14 to 26 % of the finest detail (up to about 1.5 pixels), coarser detail stays at 96 to 100 %. A plain enlargement of the old picture on the computer loses the same, so it is not the focus or the sensor.

**Measurements that led to this** (2027-01-01, 23:01 to 23:21, LOG, 4K60)

Clips with the old sensor files:

| Set | Shutter | Frame time | Frame rate | Missing frames |
|---|---|---|---|---|
| 60 fps | automatic, 16.2 ms | 17.089 ms | 58.52 | 7 of 335 |
| 60 fps | 1/125 | 17.089 ms | 58.52 | 8 in 4.7 s |
| 50 fps | 1/125 | 20.000 ms | 50.00 | 5 in 3.7 s |

So the shutter is not the cause. This was the first idea, from the exposure code of the driver, and it was wrong.

Timing at the receiver, about 36 frames each. "Picture" is the time from the start to the end of the picture, good to about 0.05 ms. The frame time is exact.

| Row length | Frame length in the file | Other change | Frame time | Picture | Frame rate |
|---|---|---|---|---|---|
| 11200 | 3152 | | 18.093 ms | 17.20 ms | 55.27 |
| 10560 (used until 2027-01-02) | 3152 | | 17.090 ms | 16.24 ms | 58.51 |
| 10440 | 3152 | | 16.907 ms | 16.03 ms | 59.15 |
| **10400** | 3100 | | **16.842 ms** | 15.97 ms | **59.38** |
| 10240 | 3232 | | 16.842 ms | 15.98 ms | 59.38 |
| 8000 | 3232 | | 16.842 ms | 15.97 ms | 59.38 |
| 10240 | 3256 | | 16.925 ms | 15.97 ms | 59.08 |
| 10164 (old attempt) | 3274 | | 17.060 ms | 15.97 ms | 58.62 |
| 8800 | 3780 | | 19.697 ms | 15.98 ms | 50.77 |
| 10560 | 3152 | sensor clock 275 instead of 313 | 17.090 ms | 16.22 ms | 58.51 |
| 10400 | 3251 | sensor clock 317 | 16.883 ms | 15.97 ms | 59.23 |
| 10240 | 3260 | link clock 142 or 128 instead of 140 | 16.925 ms | 15.97 ms | 59.08 |
| 10240 | 3260 | third clock 39 instead of 38 | 16.925 ms | 15.96 ms | 59.08 |
| 10400 | 3212 | register 2001:8190 at 3038 or 2616 | 16.842 ms | 15.96 ms | 59.38 |

- The sensor receives the clock registers (seen in the kernel log) but ignores them in this mode. So these tests do not show whether the readout or the link sets the shortest row.
- The driver works out the frame length from the frame rate and the row time in the file. If the file promises shorter rows than the sensor makes, the frames get too long.
- With the 14 mm lens the same measurement gives 16.656 ms, 60.04 fps.
- The picture was only looked at in the preview, in a dark room, with 2001:8190 changed. It looked complete. Noise and brightness were not measured.

**Not used:** the 10-bit 4:3 mode 8 has the time for 60 fps, but loses the 14 bits. Fewer rows of focus data with all 3072 picture rows was not tested. The registers that set the shortest row and the gap are not known.

**Tools:** [driver/exp_hp9.py](driver/exp_hp9.py) builds a test file, [scripts/hp9.sh](scripts/hp9.sh) mounts it, measures, and puts the normal file back (`hvoff`), [scripts/rowtime.py](scripts/rowtime.py) reads the times. [scripts/clipavg.py](scripts/clipavg.py) averages the frames of a clip and gives brightness and noise, [scripts/clipgeo.py](scripts/clipgeo.py) compares two such averages and gives the crop and scale, also in the dark, from the fixed pattern of the sensor. The old files are in `driver/work/exp/hp9/before_c60`.

**Pitfall:** after a deploy without mounting again, the camera still uses the old copy of a file. Writing into `/data/adb/x200u-camera-mod` then has no effect.

#### 4032x3024 video at 1:1

**Goal:** 27. **State:** built and partly tested in a trial, not installed. **Tests:** [Trial](#4032x3024-video-at-11-trial-2027-01-02-0224-to-0433).

- **Size:** [patch.py](patch.py) and `Pro.videoSize` give 4032x3024 at the 4K setting. The 1080p setting stays 1920x1440, which is scaled down by nature.
- **Crop in the sensor:** [video_rows.py](driver/video_rows.py) lets the video modes read 3024 rows (24 fewer at the top and 24 at the bottom) instead of 3072. The image processor then cuts 4032 columns out of 4080 or 4096. Nothing is scaled. Modes that photos use too got a copy for video, the photo modes are unchanged byte for byte.

| Lens | LOG on, up to 30 / 50 and 60 fps | LOG off, up to 30 / 50 and 60 fps | Photo |
|---|---|---|---|
| 14 mm | mode 10 / 5 | 33 (new) / 32 | 31 |
| 35 mm | 12 / 5 | 27 (new) / 26 | 25 |
| 85 mm | 23 / 12 | 41 (new) / 40 | 39 |
| Front | 7 (new) / 16:9 only | 7 (new) / 16:9 only | 1 |

- **Which mode is used:** [patch_selector.py](selector/patch_selector.py) gives Pro video its own rules. The driver accepts a mode whose ratio is within 49 of the asked `Ratio`, so an exact value does not separate 3024 rows (1354, 1349) from 3072 (1333, 1328). Video asks for 1390, photos for 1295.
- **Front:** before this, 4K video read only 4080x2616 (mode 2) and was enlarged by about 17 %. The new mode 7 reads 4080x3024. Its focus data needed an own entry: the focus table is found through a key in the mode header, and the cropped picture holds focus pixels in 378 blocks of 8 rows with offset 0, not 382 with offset 8.
- **Front, look of the picture:** the tuning files look entries up by sensor mode. A new mode without entries gets the default look, with more contrast and a warmer tone. [fronttune_patcher.py](driver/fronttune_patcher.py) copies everything mode 2 has (58 sets, LOG set included) to mode 7, and takes only the focus values from mode 1. Swapping the number 7 for 2 in `tune_patcher.py`, as for the other new modes, is not possible: that patch does not know the lens, and on 14 mm mode 7 is vivo's two-exposure 16:9 mode for HDR10+ and Dolby Vision.
- **Front, side effect in very dim light:** mode 2's lens shading fades out earlier in the dark than the one used before, so the front exposes longer: in LOG up to 0.6 stops (1/33 instead of 1/50 s at about ISO 4000), with LOG off about 0.2. Mode 1's shading keeps the exposure but makes the edges brighter and noisier with LOG off, so it was not used. An own shading entry in the LOG set is ignored, because the sensor part of the pipeline uses the same set with LOG on and off.
- **LOG off at 50 and 60 fps:** Qualcomm's lens alignment (QSAT) warps 14 and 85 mm onto the 35 mm picture, which scales them by 1.001 and 1.016. [qsol_patcher.py](driver/qsol_patcher.py) switches it off for 4032 wide video. The lenses are then lined up by vivo's own step, as at 30 fps.
- **Photo while recording at 50 and 60 fps:** without QSAT the image processor has no output for the photo (port 9). The request is dropped, its buffer never comes back, and after 4 s the camera service aborts. Scene 0x401, which the driver uses at 24 to 30 fps, copies the video picture in software instead. `qsol_patcher.py` now gives that scene to 4032 wide video on the combined rear camera at 50 and 60 fps too (stock: 0x1300). LOG, 1080p and the front are unchanged.
- **Proof of 1:1:** the driver log during a recording, `SetGenericPassScaleRatios` (both ratios 1.000000) and `PostStreamCropInfo` (crop and output 4032x3024, rest 0).
- **Tried and dropped:** a crop in the app (`Pro.crop` in `ZoomedCropRegion`). Not needed: with the cropped sensor modes the picture is exactly 1:1 without it.

#### How the selection rules are read

`libVivoModeSelector.so` reads `PD2454.json`. It checks every rule in a list, and the **last** one that matches wins. A rule without a result and without a matching child changes nothing. `Ratio` is width x 1000 / height, so 4080x3072 is 1328 and 1920x1440 is 1333. The driver first asks with the size of the video and then again with the size of the mode it got.

#### Brightness and ISO

**Goal:** 4. **Code:** [plain_modes.py](driver/plain_modes.py), [gain_patcher.py](driver/gain_patcher.py). **Tests:** [Brightness fix](#brightness-fix-2026-12-25).

The four extra bits sit on top of the 10-bit range, so the same light at the same gain fills 1/16 of the 14-bit range. In LOG, vivo's driver compensates for this. It does not do that for the added copies, so two things had to be changed.

**Gain limits** (`plain_modes.py`). Each 14-bit mode in vivo's sensor data has two exposure records:

| Lens | High-gain record | Low-gain record | Value the sensor register takes |
|---|---|---|---|
| 14, 35 mm | 22.88 to 256 | 1.43 to 16 | high gain, 16 times the normal gain |
| 85 mm | 8 to 128 | 1 to 16 | low gain, equal to the normal gain |

Gain 1 is ISO 50. The copies had inherited both records, and the driver used the first one, so manual ISO below about 1144 (85 mm: 400) was ignored. The copies now have a single record with the normal minimum: 1.43 to 256, or 1 to 128 on 85 mm.

**Sensor gain** (`gain_patcher.py`). It changes `vCalculateExposure` in the three sensor libraries, for the added modes only:

- 14 and 35 mm: the requested gain is multiplied by 16 before it is split into sensor gain and processing gain. The reported sensor gain is divided by 16 again, because the driver publishes it and also feeds it back in as the next request.
- 85 mm: the sensor gain is capped at 16. The rest becomes processing gain.

#### Black level

**Goal:** 4. **Code:** [black_patcher.py](driver/black_patcher.py). **Tests:** [Green tint in low light](#green-tint-in-low-light-2026-12-26-1803-to-1850).

**What went wrong.** At default resolution the preview and the JPG turned green in low light on 14 and 35 mm, strongest at a fast shutter speed with ISO 12800. The driver subtracts a black level from every colour before it applies the white balance. It takes the value from the tuning file (`com.qti.tuned.*.bin`), which has separate values for each sensor mode. The added modes had no entry, so they got the default values. Those are made for the 10-bit readouts, whose black rises with the gain. The black of the 14-bit readout stays at 1024. vivo's own 14-bit modes also have 1024 at every gain.

| Lens | Default value, low gain | Default value, high gain (200 and more) | Real black, 14-bit |
|---|---|---|---|
| 14 mm | 1023 to 1024 | 1032 to 1038 | 1024 |
| 35 mm | 1024 | 1027 to 1029 | 1024 |
| 85 mm | 1024 | 1024 | 1024 |

So on 14 mm about 12 codes too many were taken away. In the dark test scene (1/1000 s, ISO 12800) blue has only about 10 codes of light, red 17 and green 26. Blue and red went to zero, green was left. DNG files were not affected, because they are saved before this step.

**The fix.** [black_patcher.py](driver/black_patcher.py) adds entries for modes 31 and 32 (14 mm) and 25 and 26 (35 mm) to the two tuning files. They hold only the black level, once for the front end (`demuxblklevel142_tfe_v2`) and once for the OFE (`demuxblklevel142_ofe_v2`). Everything else still comes from the default. No existing entry changes, so High Resolution, LOG and other apps get the same values as before (`blacktab.py`, before against after: only the four new modes differ).

| Gain | 14 mm (R Gr Gb B) | 35 mm (R Gr Gb B) |
|---|---|---|
| below 45 | 1024 | 1024 |
| 45 to 75 | 1025 | 1025 |
| 75 to 115 | 1026 | 1026 |
| above 115 | 1028 1027 1027 1027 | 1027 1027 1027 1026 |

The table can hold half steps too (1027.5 for blue gave a result between 1027 and more). The values at high gain are 2 to 4 above the real black on purpose. With exactly 1024 the dark parts turned purple, because noise below zero is cut off and what is left gets brighter through the white balance. High Resolution was the reference for choosing them, with fixed and with automatic white balance.

**Tuning file format** (`com.qti.tuned.pd2454_*.bin`). Section table: pointer at 0xA0, count at 0xA4. Length minus 4 at 0x1C, CRC32 in the last 4 bytes. Sections in the file in the order 0, 3, 2, 1:

| Section | Content |
|---|---|
| 0 | module versions, 60 bytes each: index, name, version, type, node, data offset, size, data id |
| 3 | table of data objects, 16 bytes each: id, offset, size, id of the first identical object |
| 2 | tree of modes: 56 bytes for the root, then 24 bytes per node (id, value and type, leaf number, parent). 20 leaves after each mode node, one per group of modules. Type 1 = sensor mode, 2 = use case, 3 = feature, 4 = scene |
| 1 | the data |

#### Image tuning in Pro video

**Goal:** 4. **Code:** [tune_patcher.py](driver/tune_patcher.py). **Tests:** [Pro video look, LOG off](#pro-video-look-log-off-2026-12-25-1935-to-2025).

vivo's tuning files (`com.qti.tuned.*.bin`) hold separate tuning for each sensor mode number. They have no entry for the added modes, so Pro video with LOG off fell back to a default look: more contrast, and 30 to 60 % brighter than stock at the same exposure. `tune_patcher.py` changes the number used for the lookup, only in Pro video (scene 77):

| Lens | 24 to 30 fps | 50 and 60 fps |
|---|---|---|
| 14 mm | 31 to 6 | 32 to 8 |
| 35 mm | 25 to 8 | 26 to 10 |
| 85 mm | 39 to 9 | 40 to 16 |

These are the modes stock uses in Pro video. The function `ChxUtils::FillTuningModeData` exists in about 35 driver libraries, but the running driver uses the copy in `com.qti.feature2.gs.sm8750.so`. `scripts/whichlib.py` shows this by reading the driver's function pointers. Photos (scene 48) are not changed there. They use the default look, which matches stock in normal light. In low light its black level was wrong, see [Black level](#black-level).

### Pro photo

#### High Resolution

**Goal:** 8. **Code:** `Iq.raw50` in [Iq.java](app/src/x200ucameramod/Iq.java), [vas_patcher.py](driver/vas_patcher.py), [patch_selector.py](selector/patch_selector.py). **Setting:** vivo's own "High Resolution". **Tests:** [single shots](#single-shots-and-the-new-name-2026-12-26-1743-to-1750), [50 MP at every ISO](#high-resolution-with-raw-50-mp-at-every-iso-2026-12-26-0505-to-0509).

**Stock.** The app sends `vivo.control/ai_highresolution` and `vivo.control/advance_fullsize`, both 1. The preview runs in a 12.5 MP 10-bit mode (1 on 14 and 35 mm, 2 on 85 mm). For the photo, `libvivo.vas.adapter.vcf.so` (`fillCaptureControlInfo`) looks at the ISO:

| ISO | Frames | DNG | JPG |
|---|---|---|---|
| up to 500 | one 50 MP frame (mode 11 on 14 mm, 13 on 35 mm, 18 on 85 mm), switched without stopping the stream | 50 MP 10-bit | 50 MP |
| above 500, and at ISO 200 with 0.5 s | 12.5 MP | 12.5 MP 10-bit | 50 MP, enlarged |

It reports the choice as `vivo.parameter.highResolutionDngType` (1 or 0). The app requests a RAW buffer of each size and drops the unused one by that value (`CameraTarget.abortBufferForDngType`). SuperRAW with High Resolution saves 12.5 MP on all lenses.

**With the mod.**

1. The app sets the property `debug.x200u-camera-mod.raw50` to 1 when a Pro photo session with RAW starts (`Iq.raw50`, called from `q3/d.o()`). Other modes set it to 0.
2. `libvivo.vas.adapter.vcf.so` reads it where stock compares the ISO with 500: with 1 it takes the 50 MP frame at every ISO ([vas_patcher.py](driver/vas_patcher.py)). JPG only stays as stock.
3. `PD2454.json`: with `advance_fullsize` = 1 every lens keeps stock's preview mode, because only from there can the sensor switch to 50 MP. From the 14-bit mode vivo's autofocus gets a frame size of zero and the camera service crashes (`RoiBoundaryCheck`).

**Is it real 50 MP?** On 85 mm neighbouring pixels share almost no noise (0.04). On 14 and 35 mm they share about 0.6, because these sensors have 2x2 pixels of one colour and rearrange them into a normal colour pattern themselves. Stock's 50 MP DNGs are made the same way.

#### RAW+JPG and RAW

**Goal:** 12. **Code:** [Raw.java](app/src/x200ucameramod/Raw.java), hooks in [build.py](app/build.py). **Setting:** the format menu in Pro photo, with the three entries RAW+JPG, RAW and JPG. **Tests:** [RAW+JPG, RAW and JPG](#rawjpg-raw-and-jpg-in-pro-photo-2026-12-26-1907-to-1946).

- **Setting.** The app's own setting (`pref_new_raw_format_key`) stays "1" for both RAW formats, so its rules and the stock app after a reboot see plain RAW. Which of the two is meant is in the mod's own settings (`rawonly` in `x200u_camera_mod_iq.xml`, default RAW+JPG). "Restore defaults" sets the format to JPG, vivo's default, and clears the flag.
- **Top button.** The app has no RAW+JPG icon. The mod draws one in the same colour, with "RAW" above "+JPG".
- **Saving.** The app runs three save requests per photo: a temporary JPG for the gallery button, the DNG and the final JPG. The two JPG requests share a capture id, the DNG is matched to the final JPG by its time stamp. With RAW the two JPG requests run but write nothing, no entry in the media database and no file. They still report "done", because the app counts them. So no JPG is written and deleted again.
- **No DNG, keep the JPG.** If the app makes no DNG request for a photo (for example if the format changes between the shutter tap and the exposure), the final JPG is saved as usual, so the photo is not lost. If the DNG request exists but saving it fails, there is no JPG to fall back on.
- **Gallery button.** With RAW it opens the DNG. Stock marks DNGs as "only for the lock screen's list", the mod clears that mark for these DNGs. The photo counts as pending until the DNG is saved (at most 60 s), and a tap in that time waits up to 3 s, as on stock.
- **After an app start** the gallery button shows the newest photo. Stock looks only for JPGs there, the mod also accepts DNGs. With a DNG and a JPG of the same second it takes the JPG.
- The phone still computes the JPG for each shot, because its photo engine needs that step. RAW is therefore not faster than RAW+JPG.

#### Flash with RAW

**Goal:** 9. **Code:** [build.py](app/build.py). **Setting:** none. **Tests:** [Flash with RAW](#flash-with-raw-2026-12-26-0454-to-0458).

- Stock forces the flash off while RAW is on, and sets the format to JPG when the flash is switched on. [build.py](app/build.py) removes both rules (`FlashRuleState`, `ProRawRuleState`, `RawRuleSate`) and lets RAW follow the JPG rule on the telephoto lens (`FlashAddition.isNotNeedSpecialFlashDeal`).
- On 85 mm the flash goes off when switching to that lens, as with JPG, and can be switched on again there.
- Flash and manual ISO exclude each other, as stock: turning the flash on sets ISO back to automatic (seen on 2026-12-27 with ISO 400, from the menu and with one tap).

#### One-tap flash in photo mode

**Goal:** 18, built and tested on 2026-12-27. **Code:** `Flash.oneTap()` in [Flash.java](app/src/x200ucameramod/Flash.java). **Setting:** "One-tap flash in photo mode" on the Pro features page, below "Red border while recording". Saved as `one_tap_flash` in `x200u_camera_mod_iq.xml`, off by default. "Restore defaults" turns it off. **Tests:** [Front camera, 2026-12-27](#front-camera-2026-12-27-0330-to-0412).

- Off: the flash button opens vivo's menu (Auto, Turn on, Always on, Off).
- On: one tap switches between "Always on" (steady light, value 3) and off. If the flash is at Auto or "Turn on" from the menu, the first tap turns it off.
- `Flash.oneTap()` is called in `FlashPresenter.b`, at the place where the app would open its menu. vivo's checks (low battery, heat) come before that. With a manual ISO the flash does turn on, and vivo's app sets ISO to automatic 3 ms later. The menu does the same.
- Only Pro photo on the rear cameras. Pro video has only on and off and already switches with one tap on stock. On the front camera a tap always switches the white screen.

### Pro video

#### Image processing switches in LOG

**Goal:** 6. **Code:** [iq_patcher.py](driver/iq_patcher.py), [Iq.java](app/src/x200ucameramod/Iq.java). **Setting:** seven switches on the Pro features page, saved in `shared_prefs/x200u_camera_mod_iq.xml`. "Restore defaults" in the camera settings also resets them. **Tests:** [LOG switches](#switches-for-the-processing-steps-in-log-2026-12-25-2129-to-2214), [which steps run](#image-processing-in-pro-video-2026-12-25-2100-to-2115).

**Driver side.** The patches in three driver files read the property `debug.x200u-camera-mod.iq`. It has one digit per step, and `1` turns the step off. If the property is not set, everything is as on stock. The app writes the property.

| Digit | Step | Driver module | File |
|---|---|---|---|
| 1 | RAW noise filter, before the LOG curve | OFE module 5, `ABFBincorr` | `libcamxofehwl.so` |
| 2 | Noise reduction within a frame | IPE `ANR142P` | `libcamxhwlipedriver.so` |
| 3 | Noise reduction across frames | IPE `TF241P` | same |
| 4 | Extra noise reduction pass | IPE `HNR111P` | same |
| 5 | Sharpening | IPE `ASF352P` | same |
| 6 | Vignette correction | OFE module 7, `LSC` | `libcamxofehwl.so` |
| 7 | Distortion correction | vivo's video stabiliser, a flag per lens | `libeis_process.so` |

- Digits 1 to 6 only act in the pipeline `VivoOfflineReprocessVideoLog20`. It is the only LOG pipeline in the driver, so photos and LOG off are not affected.
- **Digit 7 acts in every stabilised video**, because the stabiliser does not know which pipeline it runs in. The app therefore sets it only while Pro video LOG runs, and clears it when the mode changes or the app goes to the background.
- Distortion correction only exists when Video stabilization is on. With it off, LOG video is never corrected (within about 4 px of a RAW photo). The app's own "Ultra wide-angle correction" has no effect on LOG recordings (about 1 px).
- Digits 1 to 6 use the "disabled" path the driver already has.
- The app may write `debug.*` properties and the driver may read them, so SELinux needs no change (checked against the loaded policy).
- Digits 2 to 5: once off, the step stays off until the camera is opened again. Digits 1 and 6 switch both ways while the camera runs. Digit 7 is read when the stabiliser starts.
- `camera.qcom.sm8750.so` contains the same functions, but they never run on this phone. Patching them had no effect.

**App side.** `Iq.java` is called from small hooks that [build.py](app/build.py) adds to `classes2.dex` and `classes3.dex`. It adds the switches to the settings page, saves them in its own file and writes the property when a camera session starts. The settings page is drawn over the running camera, so when it closes after a change, `Iq.closed()` sends the app's own event for a new session (`EVENT_SETTING_NOTIFY_CHANGE_CAMERA_SESSION`, the one used for a new resolution). Without that, a step could be switched off but not on again.

#### Optical and digital stabilisation

**Goal:** 7. **Code:** `Iq.optical()` in [Iq.java](app/src/x200ucameramod/Iq.java). **Setting:** "Optical stabilization" and "Digital stabilization" on the Pro features page. **Tests:** [Stabilisation in Pro video](#stabilisation-in-pro-video-2026-12-26-0400-to-0420).

Stock has one setting, `pref_video_advanced_eis`. The app reads it for the digital part (`EisAddition`) and again for the optical part (`OisAddition.videoAdvancedNeedOis`). The mod changes only the second one: its three reads now call `Iq.optical()`.

- The stock switch keeps its setting and is only renamed to "Digital stabilization". The new row "Optical stabilization" above it is saved as `optical` in `shared_prefs/x200u_camera_mod_iq.xml`. If it was never set, it is on.
- Optical off also writes `0` to the digital setting. Digital on also turns optical on. If digital is on, optical counts as on whatever is saved.
- A change applies when the settings page closes, with LOG on or off (`Iq.closed()` starts a new camera session).

#### Red border while recording

**Goal:** 13. **Code:** [Border.java](app/src/x200ucameramod/Border.java), hooks in [build.py](app/build.py). **Setting:** "Red border while recording" on the Pro features page under the row "Audio" (until 2026-12-27, 04:43 directly under "Audio level"), saved as `border` in `x200u_camera_mod_iq.xml`, on by default. "Restore defaults" turns it on. **Tests:** [Red border while recording](#red-border-while-recording-2026-12-26-2007-to-2018).

- **How.** The class that draws the grid lines (`CameraPreviewCover`, `com.android.camera.ui.commonui.coverui.f` in `classes3.dex`) hears every camera state in every mode (`onModuleStateChange`) and every change of the preview's place (`M(Rect)`). At the start of a recording the mod adds a transparent view with a 4 dp (9 pixel) red frame to the same container (`camera_cover_layout`), below the focus frame and all buttons, and puts it on the preview area the app reports.
- **When.** Shown in the states Recording, RecordingResume, RecordingCapturing (a photo while recording) and HitchcockRecording. Hidden in every other state, also while a recording is paused.
- The border is only on the screen, the recorder never sees it.

#### Zoom and lenses in Pro video (stock)

Read on 2027-01-01 from the app, the driver files and earlier dumps of `media.camera`. The mod changes nothing here. Not tried on the phone.

| | LOG off, up to 4K60 | LOG on |
|---|---|---|
| Camera the app opens | 2, all three lenses combined ("SAT"), seen at 4K60 (`bitdepth/pro/dc_logoff60.txt`) | one lens, for example 4 = 14 mm (`dc_logon60.txt`, the same on stock in `dc_stocklog.txt`) |
| Zoom before recording | across all lenses | across all lenses, the app opens another camera at 1.5x and 3.7x |
| Zoom while recording | across all lenses | only within the lens the clip started on, as digital zoom: 14 mm 0.6 to 1.5x, 35 mm 1.5 to 5x, 85 mm 3.7 to 20x |

- **Where the app decides:** `VideoAdvancedZoomManager` (`pk/c.java`, `doConfigZoomPointList`) lists Wide, Master and Tele3P5x in LOG instead of SAT. `SettingDependManager.isNeedHighFpsNewZoom` is true in LOG, and `zoomui/base/d.java` then limits the zoom while recording.
- **vivo has LOG on the combined camera for other models:** the same function uses SAT if `getAdvanceLogVersion` is 1. This phone has 2.
- **Driver, in favour:** the rules in `PD2454.json` choose the LOG sensor mode per lens. The flag for the LOG pipeline (`m_enableDCG14bitOfflinePreview`) follows the app's LOG setting; no check for a single lens was found in the part that was read. With LOG off the combined camera already runs the 14-bit 4:3 modes.
- **Driver, open:** the post-processing step asks for the DCG mode of the *logical* camera (`GetLogicalDeviceHDRDCGModeInfo`). Not known what it gets for camera 2, or whether the LOG pipeline takes frames from two sensors while the lens changes.
- **Expected problems:** LOG at 4K60 already drops frames with one sensor, and colour and brightness can jump at the change of lens.

#### Audio level in video (stock)

How the phone works without the mod. Read on 2026-12-27 from the app, the phone's files and `dumpsys media.audio_flinger`. What the mod changes is in [Audio page](#audio-page).

- **The app does not adjust the level by itself.** It records from the normal microphone source with two channels (`o8/i.java`). In Pro video it sends the position of the "Audio level" bar, 0 to 100, as `CameraRecordGain` (`AudioLevelAddition`) when recording starts and when the bar is moved. The bar only measures (RMS) for display. The last four Pro recordings sent 100.
- **The processing is in `audioserver`:** NXP LVACFS (`libvivoozo_new.so`, `lib_lvacfs.so`), one text file per mode in `/vendor/etc/lvacfs_params/4mic/`. Pro video uses `ID7_AC16_CameraPro.txt` (seen in the log as `nxplvfs_record_type=7`). By the app's code normal video uses 2 or 3 (rear, noise reduction off or on) and 0 or 1 (front).
- **No automatic gain (AGC) in these files.** The input gain is fixed. A compressor lowers loud sound: main band (from 80 Hz) 1:1 up to -18 dB, then about 3.7:1, plus a fixed 15 dB; after it an output compressor, 1:1 up to -12 dB, then 6:1, and limiters at -1 and 0 dB. The dynamics are the same in all six camera files.
- Wind noise reduction is on in all six, voice noise reduction only in 1 and 3. In normal video, zoom narrows the pickup from 1.5x. In Pro video zoom has no effect on the sound.
- Not known: whether `CameraRecordGain` acts before or after the compressor, and how many dB each step is (one rough measurement: level 48 was about 20 dB quieter than 100, in room noise that was not quite steady). It is applied by `RecordBufferConverter::setRecordVolume` in `audioserver`.

#### Audio page

**Goal:** 20, built and tested on 2026-12-27. **Code:** page in [AudioPage.java](app/src/x200ucameramod/AudioPage.java), values in [Audio.java](app/src/x200ucameramod/Audio.java), phone side in [audio.sh](driver/audio/audio.sh). **Setting:** row "Audio" on the Pro features page, below "Audio level", opens a page drawn by the mod. Stored in `x200u_camera_mod_iq.xml` (`audioLock`, `audioLevel`, `wind`, `eqOn`, `eq`). "Restore defaults" sets everything back to stock. **Tests:** [Audio page](#audio-page-2026-12-27-0443-to-0512).

Only Pro video is affected, on the rear and the front camera.

- **Level.** "Recording level" is the same 0 to 100 as the bar in the viewfinder. With "Lock audio level" on, the app always sends this level when a recording starts, and the bar shows it but does not move.
- **Wind noise reduction** can be switched off.
- **Equalizer**, five bands of up to 12 dB up or down: bass (shelf, below 200 Hz), 500 Hz, 1.2 kHz, 3 kHz, treble (shelf, above 6 kHz). The page draws the combined curve. The total volume goes down by the highest point of that curve, rounded up to whole dB, so no frequency gets louder than without the equalizer.

**No extra processing in the app.** vivo's recording software (NXP LVACFS in `audioserver`) already runs an equalizer with ten bands in every recording. The mod only fills the bands that vivo leaves unused (0, 5, 7, 8, 9); vivo's own five stay as they are.

**How a setting gets there.** The app may not write to `/vendor`. It writes the values to its own `files/x200u_audio/params`. `audio.sh watch`, started by `mount.sh` as root, sleeps until that file changes (`inotifyd`, no polling), then puts the values into `/data/adb/x200u-camera-mod/audio/ID7.txt`, which is mounted over the phone's file. It only accepts the listed names with whole numbers.

**When the phone reads the file.** Only when the recording mode changes, not at every recording. So after a change the app sends `nxplvfs_record_type=4` and then `-1`; the next recording sends 7 (Pro video) itself and the file is read again. The app also does this once after each start.

**Units in the file (measured):** band gain 1/512 dB; `QFactor` = 200 x Q for the middle bands; the shelves are first-order filters with the pole at the given frequency (so the mod shifts it by half the gain); `OutputGain` 1 dB, stock 16, after the equalizer and before the compressor.

**Known limits:** after `mount.sh off` the phone keeps the last values until another recording mode is used or it restarts. If the camera app's data is cleared, the watcher stops until `mount.sh on audio` is run again.

### Modes and switching

#### Only Pro mode

**Goal:** 10. **Code:** [Modes.java](app/src/x200ucameramod/Modes.java), hooked in by [build.py](app/build.py). **Setting:** none. **Tests:** [Only Pro mode](#only-pro-mode-2026-12-26-1658-to-1706).

| Place in the app | What happens |
|---|---|
| `SettingBusinessContext.filterBottomOrMoreModule` | only Pro stays in the mode bar's list, the list for "More" is empty |
| `SettingManager.changeSetting`, `batchChange`, `changeSettingOnCameraActivityPause` | a change to another mode is ignored |
| `SettingBusinessContext.createModuleInfo` | every mode the app starts in goes through here. Video modes become Pro video, all others Pro photo |
| `ModeIndicatorView` | the bar is invisible (the exposure settings stand in its space now, see [Layout](#layout-of-the-43-modes)) and swipes on the picture do nothing |

If the camera was opened by another app for a photo or video (`isCaptureIntent`, `isVideoIntent`), none of this acts.

#### Layout of the 4:3 modes

**Goals:** 23 and 24. **Code:** [Gate.java](app/src/x200ucameramod/Gate.java), hooked in by [build.py](app/build.py) (section "4:3 picture right below the top bar"). **Setting:** none. **Tests:** [Layout of the 4:3 modes](#layout-of-the-43-modes-2027-01-01-2145-to-2224).

The picture stands right below the top bar. Zoom bar, exposure settings and their dials stand in the black space between the picture and the shutter button, in photo and video, front and rear. Nothing of it lies on the picture, and nothing moves when a recording starts.

| Place on the screen (pixels from the top, screen 1080 x 2376) | Stock | Now |
|---|---|---|
| 4:3 picture | 312 to 1752 | 228 to 1668 |
| 16:9 picture | 228 to 2148 | the same |
| zoom bar, middle | 1540 | 1797 |
| exposure settings | 1601 to 1718 | 1909 to 2026 |
| dials, middle of the scale | 1500 | 1856 |
| shutter button, middle | 1987 | 2122 |

- **Why the shutter button moved:** the space between the picture and the shutter button was 242 pixels high. The manual focus dial needs 236 and the white balance with its two sliders more. Below the shutter button 312 pixels were empty, since the mode bar is hidden. It now stands 60 dp lower (`SHUTTER` in `Gate.java`), 177 pixels above the lower edge of the screen.
- **How it is done:** the app computes all places once at the start, from a few heights in `DimensUtils`. `Gate.picture()` changes the heights before that, `Gate.controls()` corrects the results after it. Everything that belongs to the picture (size and place, area for focusing, red border, grid, Flash mode, messages) follows by itself.
- **Places that the app computes later** go through `Gate.below` (lower edge of the picture instead of the height of the bottom bar), `zoom` (zoom bar), `dial` and `edge` (the round zoom dial), `free` (space at the lower edge of the picture that was kept free for the zoom bar: taps focus there now, and the button "Filters" stands in the corner), `down` (no sliding down at the start of a recording) and `sliders` (colour temperature and tone are 15 % smaller and closer together, the metering symbols 16 dp higher).
- **Recording time with the phone held sideways:** the app puts it in the middle of the 16:9 picture. `Gate.middle` gives it the middle of the 4:3 picture.
- **The controls stand in the same places with a 16:9 picture** (front at 50 and 60 fps, 8K, 120 and 240 fps, 16:9 photos), so nothing jumps at a switch. There they lie on the picture, as on stock, and its lower edge runs behind the shutter button.
- **Still on the picture, as on stock:** audio meter, histogram, EV box, the buttons at the right edge, short messages in the middle, and the strip with colour styles while it is open.
- **Vivo's modes for other apps** keep their own layout, moved up with the picture. Their shutter button is lower too.
- **Why it was wrong before (goal 23):** stock Pro video is never 4:3, so the app placed its controls from the 16:9 picture. In open gate the audio meter and the eye button stood across the upper edge of the picture, the exposure settings slid out of it when a recording started, and the recording time was 156 pixels off the middle with the phone held sideways.

#### Flash off after every switch

**Goal:** 17, built and tested on 2026-12-27. **Code:** `Flash.switched()` in [Flash.java](app/src/x200ucameramod/Flash.java). **Setting:** none. **Tests:** [Front camera, 2026-12-27](#front-camera-2026-12-27-0330-to-0412).

Stock remembers the flash separately for photo and video and for front and rear, and its first value in photo is "Auto". Now every switch between Pro photo and Pro video, or between front and rear, sets it to off.

- Place: `SettingGroupsManager.onCameraModuleChange`, which runs after the new mode is set and before the app applies its settings. So the flash should not light up for a moment first. `Flash.switched()` writes "0" to `pref_camera_flashmode_key` and `pref_camera_video_flashmode_key` for front and rear, lets both reload, and turns the white screen of the front camera off.
- Changing between 14, 35 and 85 mm, or leaving the app and coming back, is not a switch. What the rear flash does then is decided by [the next setting](#back-camera-flash-always-starts-off). The white screen of the front stays on after leaving and coming back. It is never stored, so it is also off after the app was closed completely.
- Log line: `flash off, <before> to <after>`.

#### Back camera flash always starts off

**Goal:** 25, built and tested on 2027-01-01. **Code:** `Flash.pause()` and `Flash.switched()` in [Flash.java](app/src/x200ucameramod/Flash.java). **Setting:** "Back camera flash always starts off" on the Pro features page, below "One-tap flash in photo mode". Saved as `rear_flash_off_first` in `x200u_camera_mod_iq.xml`, on by default. "Restore defaults" turns it on. **Tests:** [2027-01-01](#back-camera-flash-always-starts-off-2027-01-01-2226-to-2239).

- On: the rear flash goes off each time the camera is left (another app, the gallery) and at each start of the app, for photo and video and for every flash value (Auto, Turn on, Always on).
- Off: the flash only goes off [at a switch](#flash-off-after-every-switch). Otherwise vivo's app keeps the last value, also after it was closed.
- The camera's own settings pages do not count as leaving. vivo's app turns the light off there by itself and on again afterwards.
- Place: `CameraActivity.onPause`, over the hook that was already there (`Iq.pause`), so there is no new hook. `Flash.pause()` writes "0" into the app's storage for the rear and into the value it holds (`mValue`). It does not use `reloadValues()`, which would also drop a value that vivo forces at the moment, for example off on 85 mm.
- If the app is killed while the light is on, `onPause` does not run. Then `switched()` writes the "0" at the next start, before the app reads its settings.
- The front camera is not touched. Log lines: `rear flash off, camera left` and `flash off, start to <mode>`.

### Front camera

**Goals:** 14 to 17, 19, 21 and 22, installed and tested on 2026-12-27, goals 21 and 22 on 2027-01-01. **Code:** [Front.java](app/src/x200ucameramod/Front.java) and [Flash.java](app/src/x200ucameramod/Flash.java), hooked in by [build.py](app/build.py), and the driver patches named below. **Tests:** [direction of the button](#direction-of-the-front-button-2027-01-01-2117-to-2128), [black photos](#black-front-photos-2027-01-01-2038-to-2057), [2026-12-27](#front-camera-2026-12-27-0330-to-0412), [Flash mode](#flash-mode-with-a-light-top-bar-2026-12-27-0420-to-0427), [2026-12-26](#front-camera-2026-12-26-2313-to-2347). What is not tested is in [Open work](#not-tested).

#### Front sensor

The sensor is a Samsung S5KJN1. Its driver file (`com.qti.sensormodule.pd2454_s5kjn1.bin`) has these modes, all 10-bit RAW. There is no 12- or 14-bit mode and no DCG:

| Mode | Size | Fastest |
|---|---|---|
| 0 | 8160x6144 | 10 fps |
| 1 | 4080x3072 | 30 fps |
| 2 | 4080x2616 | 30 fps |
| 3 | 4080x2296 | 30 fps |
| 4 | 3840x2160 | 60 fps |
| 5, 6 | 2040x1536, 2040x1136 | 30 fps |

So 4:3 video from the front is limited to 30 fps by the sensor. Vivo's rules already choose mode 1 for the front camera when the video is 4:3 (`"Type": "Ratio", "==1333"`), and mode 2 when it is 16:9. With open gate all front video in Pro up to 30 fps is 4:3.

#### Hooks in the app

| Place in the app | What happens |
|---|---|
| `FeatureConfig_meat_PD2454.isSupportModule` | says yes for Pro photo and Pro video on the front camera |
| `VCameraInfo.C` (camera library) | the front camera's list of modes gets `Advance` and `VideoAdvanced` |
| `SettingSharePreference` (read, write, remove) | stock keeps EV, shutter, ISO, focus, white balance, metering and LOG once per mode, for front and rear together. On the front camera they now go under a mode name of their own, `advanced_x200u_front` and `video_advanced_x200u_front`. Stock ignores these names. Flash, video resolution and frame rate were already separate for front and rear |
| `SettingGroupsManager.onCameraFacingChange` | these settings are read again when the camera changes |
| `circlegroup.a` (zoom bar) | the button, and a bar with the rear lenses while the front camera is in use. Before each redraw of the interface both take over the angle of the app's own first lens button (`Front.rotate`), so no hook for turning is needed |
| `b2.D` (camera library) | the library drops every setting that is not in a list for the camera and mode. For the front camera that list has no entry for Pro, so EV, shutter and ISO never reached the driver. In Pro the front camera now gets the list of the rear cameras |
| `SettingSupportManager.isSupportModuleForFacing` | the app stays on the front when it switches between Pro photo and Pro video |
| `VivoCharacteristicsManager.getCameraIdInfo`, `CameraTypeZoomManager.getRealSupportCameraType` | the front camera always has the lens "Master" in Pro (crash at start and "Failed to open camera", see [Faults fixed](#faults-fixed-on-the-front-camera)) |
| `ExposureCompensationCommand`, `SensitivityCommand` | 2 stops less exposure in LOG, see [LOG on the front](#log-on-the-front) |
| `getCurrentVideoQualityFpsDefaultKey`, `getVideoQualityFpsDefaultRelativeList`, `VideoAdvancedDefaultFpsQualityConfigurer` | the front's own default video quality |
| `FlashPresenter` | the flash button switches Flash mode |

#### Driver changes for a picture

Three things in the driver had to change before the front camera worked in Pro:

1. **Stream map.** The driver has a list of internal streams per scene. For Pro photo (UI mode 16) `fitCameraSceneMode` in `libvcf_configure.so` always takes scene 0x600, whose streams belong to the wide, ultrawide and tele camera. On the front camera all of them are dropped, so the sensor had no output. The app gave up after 5 seconds ("open camera time out"). Now a front session takes scene 0x100, the same as vivo's front photo mode ([qsol_patcher.py](driver/qsol_patcher.py)). Rear sessions are unchanged.
2. **Sensor mode.** `PD2454.json` asked for a 14-bit 4:3 mode. The front sensor has none and the driver then fell back to mode 0 (8160x6144 at 10 fps). Its frames do not fit the 12.5 MP buffer and the camera service crashed (`tombstone_02`, "grallocBufferSize 15728640 is less than TotalSize 62914560"). Now camera 1 uses `PHOTO` (mode 1, 4080x3072, 30 fps) in Pro photo and `4k60` (mode 4) in Pro video at 50 and 60 fps ([patch_selector.py](selector/patch_selector.py)). At 30 fps vivo's table already has a front rule.
3. **RAW photos.** The first DNG held only zeros. The front sensor delivers packed 10-bit data (format 0x25), the DNG buffer is 16-bit (0x20), and vivo's `ImageBuffer::copyBuffer` in `libvcf_features.so` refuses to copy between the two ("imageFormat mismatch: 0x25 -> 0x20"). [copy.c](driver/front/copy.c) replaces that one call: it unpacks the data (today it also sums or sorts 50 MP frames, see [the next section](#raw-with-as-many-bits-as-possible)), and hands every other case to vivo's function. Built by [build.sh](driver/front/build.sh).
   - The first version was checked in an emulator with [test_copy.py](driver/front/test_copy.py): right values at 4080 and 8160 pixels width, nothing written past the end of a row or the picture. That script is outdated: with the installed library it stops with an error (tried on 2026-12-27, 04:32).
   - Use [test_sort.py](driver/front/test_sort.py), which does not cover the plain unpacking; that is only checked by real photos.

#### RAW with as many bits as possible

The sensor only sends 10 bits. In its 50 MP mode the colours come in groups of 2x2 pixels of the same colour (quad Bayer). Summing each group in one shot gives real 12-bit values at 12.5 MP. Measured on the same scene, noise in the dark in 10-bit codes:

| ISO | 12.5 MP mode (10 bits) | 50 MP summed (12 bits) | Better |
|---|---|---|---|
| 72 (the lowest) | 0.58 | 0.32 | summed, by 0.85 stops |
| 6400 | 3.6 | 6.9 | 12.5 MP mode, by 0.94 stops |

Brightness is the same in both (ratio 0.97 to 0.99). By a simple noise model the two are equal near ISO 530, so:

| Front Pro photo with RAW | Up to ISO 500 | Above |
|---|---|---|
| default resolution | one 50 MP shot, summed: 12.5 MP, 12-bit | one 12.5 MP shot, 10-bit |
| High Resolution | one 50 MP shot, 10-bit | the same |

The DNG of the summed shot uses the levels of the rear 14-bit DNGs (black 1024, white 16368), so its values go in steps of 4. The price of the 50 MP readout: the sensor takes about 100 ms to read a frame (12.5 MP: 33 ms at most), so fast movement is skewed more, and the photo starts about 0.4 s later.

How it is done:

- `PD2454.json`: vivo's Pro rules never let the front camera change to its 50 MP mode. Added the rule that vivo's own photo mode has (`SCENARIO` 2 gives `REMOSAIC`).
- `Iq.raw50` in the app asks for the 50 MP frame (`advance_fullsize`) and sets `debug.x200u-camera-mod.raw50` to 2 and `debug.x200u-camera-mod.front` to 1. `CameraTarget.abortBufferForDngType` would drop the 12.5 MP buffer after a 50 MP frame, so it is switched off for these sessions.
- [vas_patcher.py](driver/vas_patcher.py): with 2, a manual ISO of the photo decides. vivo compares the ISO of the preview, which runs with a short shutter speed and more gain when the photo has a long one.
- [copy.c](driver/front/copy.c) sums or sorts. Sorting gives the normal pattern G R / B G: green is interpolated along the direction with less change, red and blue follow from the colour difference. The JPG chain needs the sorted frame too, otherwise the JPG is purple with a mosaic. Sorting takes 26 to 40 ms, summing 4 to 15 ms. [test_sort.py](driver/front/test_sort.py) runs the same code on the phone outside the camera: sums exact, nothing written past a line, 48.8 dB against a known picture (only swapping pixels: 44.3 dB).

#### Black front photos in Lightroom

Reported on 2027-01-01. Every DNG made from a 50 MP frame of the front camera was affected: the summed 12-bit photos up to ISO 500, and High Resolution at any ISO. The picture data was right. 12.5 MP photos above ISO 500 and all rear photos were fine, so it happened only in good light or in High Resolution.

- **Cause.** Android writes the field BaselineExposure as log2(`postRawSensitivityBoost` / 100) (`libandroid_runtime.so`, 0x2ac0c4). vivo's driver reports a boost of 0 for these frames, which gave -21474836.48 stops. Lightroom multiplies by that, so no slider helps. Culling Room shows the photos, so it evidently does not use the field. The mod asks for these frames, and its tests before 2027-01-01 never looked at this field.
- **Fix.** `Pro.gain()` in [Pro.java](app/src/x200ucameramod/Pro.java) corrects the capture data before the DNG is written. A boost of 0 becomes ISO / 3225 x 100, at least 100. 3225 is the highest ISO the front sensor does by itself, read from the 16 normal front photos on the phone (ISO 478 to 24000, all within 0.01 stops). One of the two ISO fields was 0 as well with manual ISO or shutter (`vivo.feedback.proModeSensitivity`, an integer that holds the bits of a float). It now gets the real ISO. The EXIF ISO was always right.
- **Older photos.** [dngfix.py](scripts/dngfix.py) repairs them: it sets the field to 0 and changes nothing else. That is right for the summed photos up to about ISO 500. A High Resolution photo at high ISO then opens, but darker than it should.

#### LOG on the front

vivo's LOG pipeline only starts for cameras with DCG and two exposures. Four things were needed, all only for camera 1:

1. *Input.* The pipeline takes its RAW frame over a link and from a port that the front does not have. `frontlog_patcher.py override` and `gs` connect it to the port that exists. Without this the camera service crashed (`tombstone_03`). A later crash after LOG is in [Faults fixed](#faults-fixed-on-the-front-camera).
2. *Tuning.* The front's tuning file has no set for LOG, so normal tone curves came on top of the LOG curve (black at 180 of 255). `fronttune_patcher.py` adds one: 23 modules, tone mapping off, colour tables from the 35 mm LOG set, colour matrix calculated for this sensor, black level changed from 480 + x to 0 + (480 + x), because the first LOG step subtracts only the second part. `frontlog_patcher.py rtpp` and `gs` make the driver choose it.
3. *Room for highlights.* On the rear cameras vivo's exposure control takes 16 times less gain in LOG and leaves 4 stops above normal white. On the front, white sat at the end of the range. Now the app asks for 2 stops less exposure (EV -2 in automatic, manual ISO divided by 4), and `loglut_patcher.py` reads the curve at 1/4 of the RAW value. The ISO on the screen is the one that gives the same brightness as on the rear, the sensor runs at a quarter of it. Cost by the noise measured on 2026-12-26: 0.3 to 0.7 stops in the shadows at ISO 800, nearly nothing from ISO 1600. Preview and clips on the phone have the right brightness; the room for highlights itself was not measured.
4. *How the curve library knows the camera.* The app sets `debug.x200u-camera-mod.frontlog` when a session starts. The wrapper `libvivo.vaf.algo.loglut.so` reads it and leaves the shift (0 or 2) in an unused word of `liblog_lut.so`, whose loop fills the table for the graphics chip once per session. The frame size could not be used, 85 mm also delivers 4080x3072. The small program for the graphics chip was left alone, because compiled copies of it are kept in `/data/vendor/camera`.

#### Open gate and default quality on the front

- **Open gate (goal 15).** `Pro.video()` now also says yes for the front camera at up to 30 fps: 4080x3072 (4K) or 1920x1440 (1080p). At 50 and 60 fps it stays 16:9. 8K, 120 and 240 fps are greyed out in the front camera's menu, the sensor cannot do them.
- **Own default video quality (goal 16).** Stock keeps one "Default video quality" per mode and has a second line for the front camera only in the normal video mode. Pro video now shows the same two lines, rear and front. The front one is stored under `pref_multi_video_front_quality_fps_default_value`, a key that belongs to a mode that is off. Choices: 1080p and 4K at 24, 25, 30, 50 and 60 fps, first value 4K at 30 fps.

#### Flash mode on the front

**Goals:** 14 and 19. **Code:** [Flash.java](app/src/x200ucameramod/Flash.java). The app's flash button switches it on the front camera with one tap. It is off again after every switch, see [Flash off after every switch](#flash-off-after-every-switch). While it is on:

- 75 % white lies over the picture, so the picture can still be seen. Everything around it, with the app's top bar, has one light grey, 216 of 255 (`AROUND`). That is about the brightness of the picture under its layer (mean 211 to 222 in the dim test room). It is a fixed value and does not follow the picture;
- the white starts at pixel 100 of 2376: height of the status bar (92, the lens ends at 91) plus 8. Above that a black strip lies over everything in the top bar. It is needed because the app gives its top bar a dark background while a menu is open, and the swap below would turn that white, right over the lens;
- the controls, the top bar and its menus are drawn with light and dark swapped, so they can be seen on the light ground. The app creates the menu (`camera_top_1_5`) when it is opened for the first time, so it is swapped when it appears. The thumbnail is not changed;
- the screen runs at full brightness, and goes back afterwards. The app sets its own brightness when the user leaves it, so `Flash.light()` compares with the real value of the window each time.

It is light only: nothing of it is in the photo or video. vivo's own front flash is not used.

#### Faults fixed on the front camera

| Fault | Cause | Fix |
|---|---|---|
| **Automatic exposure was stuck** at ISO 250 and 1/60 s in the first builds | The library dropped the app's EV, shutter and ISO (row `b2.D` in [Hooks in the app](#hooks-in-the-app)). The driver takes any shutter speed and ISO in a request as manual values, and without the app's "automatic" (0 and 0) the preset 1/60 s and ISO 250 stayed in | the hook in `b2.D` |
| **Switching between Pro photo and Pro video went back to the rear** (seen on 2026-12-26 at 23:48:29) | The app has a second list of modes per camera (`isSupportModuleForFacing`), Pro was missing there | Pro added. Fixed and tested |
| **"Failed to open camera"** for about 2 s after each clip and after a change from rear to front | `CameraTypeZoomManager.getRealSupportCameraType` has no list of lenses for the front camera in Pro, so the app refused every zoom value | `Front.lenses()` returns "Master" |
| **The lens bar sat 22 pixels lower** than the rear one | vivo's lens bar is 48 dp high and aligned to the bottom, the front camera's was 28 dp | it now has 10 dp of space above and below |
| **Crash at start** (2026-12-27, 03:17), 4 of 4 times: `NullPointerException` in `BaseZoomModelImpl.supportZoom`, no zoom range | see below | `Front.lens()` |
| **Crash after LOG** (2026-12-27, 03:31:20): going from front LOG video to front Pro photo crashed the camera service (`tombstone_04`, null pointer in `vcf::BufferQueue::notifyRdiRtReqSubmit`) | see below | `frontlog_patcher.py override` |
| **In 8K a tap in the middle of the picture switched to the front camera** (found 2027-01-01, 22:19, present since goal 14) | In 8K the app hides all lens buttons of the rear. The front button took its height from the bar, so it stretched over the whole screen, 63 pixels wide | the button has a height of its own, 48 dp like the lens buttons. In 8K it stands alone in the place of the zoom bar |
| **The front button was turned 90 degrees** against the other lens buttons, sometimes (reported 2027-01-01) | see below | `Front.rotate()` |

**Crash at start.** The second list of modes (`isSupportModuleForFacing`) also made the app start on the rear camera whenever the front one had been used last. With Pro in the list the app now starts on the front, and crashed. Cause, from the code: at a start in Pro video with LOG on, `doGetCameraTypeByIntent` returns the ultrawide lens ("Wide") if the default lens is 0.6x, which is fixed for this phone, and does not check the facing. The front camera only has "Master", so there is no zoom range for it. Fix: `Front.lens()` in `VivoCharacteristicsManager.getCameraIdInfo`, where every camera entry is made, always gives the front camera "Master" in Pro. Log line: `front lens instead of Wide`. Tested 03:30: the app starts on the front in Pro video with LOG on, no crash, log line present.

**Crash after LOG.** vivo's driver sets `m_enableDCG14bitOfflinePreview` in a LOG session but does not clear it in the next session without LOG (`m_IsLog2` is cleared). On the rear that does no harm. The front changes for LOG check only that flag, so they stayed on: the RAW stream came in format 0x144 instead of 0x25 and vivo's code made no buffers for it. Now `frontlog_patcher.py override` clears the flag for camera 1 at the start of every session without LOG. Tested 03:34 to 03:35: 4 switches between front LOG video and front Pro photo, no crash.

**Turned front button.** The mod stored the last angle in a static variable, which lives as long as the app's process. vivo's own buttons are new each time a camera screen opens and start upright, and vivo reports an angle at opening only if it is not 0. So after a camera screen had been closed while the phone was sideways, the next one opened upright had the front button still on its side, until the phone was turned once. This happens when the old screen is gone but the process is still running, for example after the camera was used from the lock screen. Now nothing is stored: before each redraw the button and the front camera's bar copy the angle of `z.r[0].p0`, the part of vivo's first lens button that turns. They also turn step by step with it now, before they jumped at once. The area for taps is now computed from the bar, which never turns, and not from the angle.

**Cost.** One comparison per redraw of the interface, on average 0.02 ms, at most 0.31 ms, of the 8.3 ms a frame has at 120 Hz. The preview has its own surface and does not trigger it. Photos and recording are not involved.

## Tried and not used

Records only. Apart from the normal 50 MP shot, nothing in this section is in the mod, in `targets.txt` or on the phone.

### 50 MP with more than 10 bits

Goal: 14 bits at 50 MP on 14 and 35 mm, as many as possible on 85 mm. Tests from 2026-12-26.

| Way | Lenses | Result | State |
|---|---|---|---|
| [One normal 50 MP shot](#what-one-shot-can-do) | all | 10 bits | this is what the mod uses |
| [The sensor merges two gains itself](#register-tests-on-14-mm) | 14 mm | works only at 12.5 MP. About 90 register variants did not change that | not possible |
| [One 200 MP shot, summed](#one-shot-with-12-bits-on-85-mm-the-200-mp-readout) | 85 mm | 12-bit values: finer steps, not more highlights | measured, never in the mod |
| [Two 50 MP shots at two gains, merged](#two-frames-at-two-gains) | all | 14 bits, 2.3 to 2.65 stops cleaner shadows | in the mod on 2026-12-26 from 09:46 to 17:39, then removed at the user's request |
| [14-bit shot at 12.5 MP instead](#high-resolution-in-14-bit-125-mp) | all | 14 bits, but not 50 MP | given up at the user's request |

#### What one shot can do

- **10 bits on all three sensors** (for 12 bits from the 200 MP readout of the 85 mm sensor see the next section). On 85 mm too: all its 8160x6144 modes (1, 14, 18, 20, 30) send RAW10 (read again on 2026-12-26 from vivo's sensor file).
- **The user's own High Resolution DNGs from before the mod** (January to 2026-12-15) confirm it: all 332 from 85 mm (8160x6144) and all 818 from 14 and 35 mm (8192x6144) have white level 1023, which is 10 bits ([scripts/heads.py](scripts/heads.py)). They go up to ISO 1092 and 2442, so older firmware took 50 MP frames above ISO 500 too, or the limit is not ISO alone.
- The sensor merges its two gains only in the readout that combines 2x2 pixels, which is 12.5 MP.
- **14 and 35 mm** (checked 2026-12-26, 18:00): none of their modes is larger than 8192x6144, so there is nothing to sum down to 50 MP. All modes with 8192 columns are 10-bit in vivo's sensor data: 0, 4, 11 and 20 on 14 mm, 0, 4 and 13 on 35 mm. Overexposed RAW frames (ISO 3200, 33 ms) from every one of them stop at 1023. Their only modes above 10 bits are the 14-bit ones at 4096 wide (5 and 10 on 14 mm, 5 and 12 on 35 mm).
- A new sensor mode would need Sony's register documentation, which is not available here.

Rawr does not get around this:

| Rawr lens | Sensor mode it forces | Files on the phone, 2026-12-21 |
|---|---|---|
| H14 (14 mm) | 0, 10-bit | 8192x6144, black 64, white 1023 (2 files read) |
| Q35 (35 mm) | 4, 10-bit | 8192x6144, black 64, white 1023 (2 files read) |
| Q85 (85 mm) | 1 | 8160x6144, black 256, white 4092, so 12-bit (2 files read) |

The user says that the installed Rawr has no 14-bit support at all. The guide in `vivo-x200u-rawr-dcg14` describes one, at 4096x3072 only. One Q35 file has codes up to 1698, above its own white level. The reason was not looked into.

#### One shot with 12 bits on 85 mm: the 200 MP readout

Overlooked here until 2026-12-26, 17:45, the user pointed it out. The 85 mm sensor's mode 0 sends 16320x12288 in RAW10 (7.5 fps, colour blocks of 4x4 pixels). Four pixels of one colour summed give 8160x6144 with black 256 and white 4092, so 12-bit values from one shot. It was described to the user on 2026-12-24 for the Rawr app and was never part of this mod. Works with the test program when only RAW is requested (`yw=0`, with a preview stream every frame fails).

Measured against mode 18 with the same light, ISO and time, normal sensor in the phone, table scene ([scripts/sum200.py](scripts/sum200.py), [scripts/sum200b.py](scripts/sum200b.py)); noise per 50 MP pixel in 10-bit steps:

| | 200 MP summed | 50 MP, mode 18 | Advantage of 200 MP |
|---|---|---|---|
| dark noise, ISO 100, 1 ms | 0.544 | 0.904 | 0.73 stops |
| dark noise, ISO 400, 1 ms | 1.592 | 1.224 | -0.38 stops |
| noise at signal 80, ISO 100, 100 ms | 2.911 | 2.000 | -0.54 stops |
| noise at signal 315, ISO 400, 100 ms | 11.236 | 10.484 | -0.10 stops |
| light at which it clips (40 ms) | 34.6 x | 34.9 x | none |
| readout of one frame | 134 ms | 42 ms | |

So the two extra bits are finer steps, not more highlights, and the noise is only lower in the deepest shadows at low ISO. The two merged 50 MP frames give 4 stops more highlights at every ISO and take 2 x 42 ms. A first comparison at 125 ms with alternating gain is not valid (frame brightness changed).

#### Two frames at two gains

Measured with normal sensor files, 2026-12-26, 06:06 to 06:08. The gain alternates between ISO 100 and ISO 1600 from frame to frame, same exposure time, dark scene. Noise is given in ISO 100 steps of the 10-bit data.

| Lens | Mode, size | Time between frames | Noise ISO 100 | Noise ISO 1600 / 16 | Gain in the shadows |
|---|---|---|---|---|---|
| 14 mm | 11, 8192x6144 | 33.3 ms | 0.488 | 0.097 | 2.34 stops |
| 35 mm | 13, 8192x6144 | 33.3 ms | 0.479 | 0.095 | 2.33 stops |
| 85 mm | 18, 8160x6144 | 41.7 ms | 0.839 | 0.134 | 2.65 stops |

For comparison, the sensor's own 14-bit mode at 12.5 MP (31) has 0.081. Merge rule: where the ISO 1600 frame is not close to white, use it divided by 16, otherwise use the ISO 100 frame. The result needs 14 bits. The price is that the two frames are not taken at the same moment, so fast movement and hand shake can show where the picture changes from one frame to the other.

#### The merge inside vivo's photo path

Part of the mod on 2026-12-26 from 09:46 to 17:39. Its sources stay in [driver/hdr50/](driver/hdr50/). Bit depth and property names in this section are those of that version.

**How a High Resolution photo runs,** from the driver log: `fillCaptureControlInfo` in `libvivo.vas.adapter.vcf.so` plans the frames. The driver switches the next N preview frames to 50 MP and collects them. `ScBufferManager::createRdiMap` (`libvcf_session.so`) hands them to the photo request. `CopyNode` (`AlgoEntrance::processRequest` in `libvcf_features.so`) copies the frame into the app's RAW buffers. Then come RAW to YUV and YUV to JPG.

**The patches** are C files in [driver/hdr50/](driver/hdr50/), put into the free space of the libraries by [inject.py](driver/hdr50/inject.py) and built by [build.sh](driver/hdr50/build.sh):

| File | Library | What it does |
|---|---|---|
| `vas.c` | `libvivo.vas.adapter.vcf.so` | plans two 50 MP frames for RAW in High Resolution |
| `aec.c` | `hw/camera.qcom.so` | gives the second picture 4 stops less exposure: gain first (down to 1.43), then exposure time. From 160 ms on only the time is reduced |
| `merge.c` | `libvcf_session.so` | merges both into the first frame's buffer, 14 bits, black 1024, white 16368. One step of the 10-bit frame is one step of the result. From value 640 the darker frame is mixed in, from 896 on only the darker one is used. The ratio is measured in the picture (16 if there are too few bright pixels). [align.h](driver/hdr50/align.h) first finds the movement between the frames. Sets a marker in the top bits of the first 8 pixels |
| `restore.c` | `libvcf_features.so` | after the copies for the app, turns the marked buffer back into 10 bits, because the JPG is made from it |

The app sets the DNG levels itself: `Pro.dng` already recognises 14-bit data by its values.

**Exposure and frames.** The mode switch reaches the sensor one request late, together with one exposure. So the exposure of request 3 lands in picture 2 (measured with three pictures: mean above black 6.8, 0.7 and 6.9). The first two requests always share one exposure, the driver repeats it on purpose. What does not work: an EV in the frame plan, and changing the exposure in auto exposure (`VAEStatsProcessor`, `PublishPropertyPoolFrameControl`). The change has to be made in `SensorDevice::ExecuteProcessRequest`.

**Switching it on from the app.** `q3/d.o()` (session parameters of Pro photo) sets the flag, `x8/k.s()` clears it in other modes. `s()` runs after `o()`, also in Pro photo, so it compares the mode's id with the one `o()` saw. Two mistakes on the way: the first two versions cleared their own flag, and the version of 09:24 crashed the app at every start (VerifyError: `p0` is reused at the end of `o()`; the id is now read at its start).

**Alignment.** The picture is split into 4 x 3 areas. In each one the sums over columns and rows of both frames are compared at shifts of up to 64 pixels. One movement and one rotation for the whole picture are made from the results. The shift used is always even, so the colour pattern stays the same. [test_align.py](driver/hdr50/test_align.py) runs the same code on the PC with real photos that are moved by a known amount:

| Movement (5 cases on 3 photos) | Found | Bright pixels off by more than 30 %, without / with alignment |
|---|---|---|
| none | 0 | 0 % / 0 % |
| 6, -14 pixels | exact | 9 to 42 % / 0 % |
| 12, 8 pixels, 2 stops brighter | exact | 0.7 to 5 % / 0 % |
| -40, 22 pixels, turned 0.1 degrees | within 2 pixels | 15 to 61 % / 4 to 9 % |
| 8, 0 pixels, turned -0.25 degrees | within 2 pixels | 11 to 56 % / 0 to 8 % |

**Dark flash when switching lenses.** With RAW and High Resolution on, each lens switch showed the old lens about 4 stops too dark for 65 to 74 ms, then a bit too bright. Cause: `aec.c` makes the third photo request in a row darker. The driver also sends three such requests when the lens changes. Now it also checks how many requests ago the sensor mode changed: 2 in a photo, 86 in the lens switch that was logged. Only up to 3 counts as a photo. A first version of the fix allowed only 1. It removed the flash but also stopped the merge (three 10-bit DNGs), so it was not used.

| Screen recording ([scripts/sw.sh](scripts/sw.sh), `swvid`) | Lens switches | Dark moments |
|---|---|---|
| before, RAW, High Resolution | 4 + 4 | 4 + 4, down to 9 to 12 % brightness |
| before, RAW, default resolution | 3 | 0 |
| before, JPG, High Resolution | 3 | 0 |
| fixed, RAW, High Resolution, 16:53 | 4 | 0 |
| fixed and installed, 17:02 | 4 | 0 |

Photos with the fix: 14, 35 and 85 mm auto (measured ratio 15.81, 15.81, 16.71), 14 mm at 1 s (15.65) and 14 mm with flash (15.96), all merged. With the installed version one more photo per lens, all 14-bit 50 MP DNGs.

#### Tests of the merge

**First result, 14 mm, 09:12:** gain 122.7 and 4.0 at 50 ms, merge 43 ms, turning back 8 ms, DNG 8192x6144 with values up to 7872 (10-bit data ends at 1023), 1367 different values, JPG normal.

**All three lenses, 09:12 to 09:24** (flag set by hand):

| Photo | Lens, mode | Gain, exposure | Mean above black | Ratio used | Merge | DNG |
|---|---|---|---|---|---|---|
| m_1 | 14 mm, 11 | 122.7 -> 4.0, 50 ms | 14.7 / 1.33 | 16 (too dark to measure) | 43 ms | values up to 7872 |
| m35_2 | 35 mm, 13 | 91.7 -> 4.0, 60 ms | 27.6 / 2.04 | 16 (too dark) | 53 ms | not read |
| m85_1 | 85 mm, 18 | 64 -> 4.0, 100 ms | 16.0 / 0.98 | 16 (too dark) | 50 ms | 8160x6144, up to 1233 |
| b14_2 | 14 mm, 11 | 64, 1 s -> 62.5 ms | 120.8 / 8.85 | **15.72 measured** (201,791 pixels) | 62 ms | up to 16102 |

b14_2 was overexposed on purpose. The change-over has no gap (every value from 0 to 959 above black occurs, [scripts/seam.py](scripts/seam.py)). 8147 pixels were clipped in the darker frame too and ended at 16102, below the white level 16368, which can tint highlights. Since 09:24 `merge.c` sets them to 16368. The photo labelled m35_1 was really 14 mm (tap missed).

**Final tests, 09:27 to 09:49**, flag set by the app, lying still on a table:

| Photo | 14 mm | 35 mm | 85 mm |
|---|---|---|---|
| auto, dim | merged | merged | merged |
| overexposed by hand | ratio 15.72 (1 s) | 16.74 (1 s) | 16.24 (4 s, merged 8.4 s after the start) |
| flash "Turn on" | 16.02 | 16.09, with alignment 16.00 | 16.57 |
| ISO 100, 1/8 s | not taken | merged | not taken |
| with alignment, dim | shift 0 | shift 0 | shift 0 |

Merge and turning back take 59 to 75 ms with alignment. Three quick taps gave two photos (not compared with stock). The marker is gone from every DNG that was read, black 1024, white 16368. In the 85 mm flash photo values reach 16368, where the JPG is white. Flag on only in Pro photo with RAW and High Resolution: off for JPG, default resolution, Photo, Video, Pro video, home screen and screen off, on again after coming back. Default resolution DNGs are unchanged (4096x3072 and 4080x3072, three read). A photo in Photo mode and a Pro video clip were saved. No crash record.

Sample files of the merged version: `bitdepth/samples/highres_14bit_*_flash`, one DNG and JPG per lens.

Test helpers: [scripts/sw.sh](scripts/sw.sh) (`swvid` records lens switches and `shvid` a shutter press, both find dark moments, `hshot`, `fmt`, `pmode`), [scripts/hdr.sh](scripts/hdr.sh) (`load`/`unload` test libraries, `qshot` takes a photo and prints what the patches logged, needs `logon` and `pset dbg=1`; `scam` opens the camera over the lock screen), [scripts/dng50.py](scripts/dng50.py) (what is in a DNG), [scripts/syms.py](scripts/syms.py), [scripts/plt.py](scripts/plt.py), [scripts/lsdis.py](scripts/lsdis.py). Test properties `debug.x200u-camera-mod.`: `hdr50` (on), `f` (frames), `nomerge`, `dbg` (log lines).

#### Register tests on 14 mm

Could the sensor (`imx06c_wide`) merge its two gains at 50 MP? No:

| Test | Result |
|---|---|
| Output set to RAW14 (0112, 0113, stream type 45) | works at 50 MP, no errors, but only 10-bit data times 16 |
| 3180=1 (dual gain readout) alone | rows arrive on virtual channels 0 and 1, but never as a complete frame (error 0x20000, frame without end). Also with a receiver set up for channel 1 |
| 3180=1 with vivo's merge registers (3182, 3206, 320b, 320d, 32d8 to 32db) and 3148, 31e4, 31e5 | one RAW14 picture of 8192x6144 at the normal frame rate, no errors. But still 10-bit data times 16, plus an offset of 960 |
| 31e4 and 31e5 set to 0x41 at full resolution | turns the second reading off again, which is why the row above has no more bits |
| Dual gain with the merge really on | the number of rows halves: 6144 requested gives 3064, 3056 gives 1540, 12288 wraps round (13-bit counter) and gives 2060. So the merge needs two rows for each one it puts out |
| Same in vivo's cropped full-resolution mode 21 (4096 wide) | same, so the width is not the limit |
| 3005 = 2 or 3 | empty picture at full resolution |
| 3006 | no effect |
| 3144 = 1 | halves the signal |

What the registers do, found by switching them off in vivo's 12.5 MP 14-bit mode 10: 32d8/32d9 is the offset (0x0f00 = 960), 3182 is the ratio between the gains. The output there is high gain reading x (16 / ratio) + offset. 3205 and 3206 set to 1 let the sensor rearrange the colours at 50 MP (modes 11 and 13), 0 gives the raw 2x2 colour blocks (mode 4).

**Pitfalls**

- Register values are shared between all modes in the file. Overwriting one changes others. A register has to point to another stored value.
- Slots that work for tests on 14 mm: 1, 2, 3, 4, 6, 8, 15, 17, 21, 30. The others give no frame whatever is in them.
- Copying a whole mode header makes the driver crash at start, again and again (`EnumerateSensorModes`). Only the numbers may be copied. `exp.sh` puts the normal files back when that happens.
- The first frame request after a driver restart often fails. Always run a control first.
- Changing the row length (`llp`) breaks the unchanged control mode too.
- Modes 31 and 32 (added by the mod) share their register list with 10 and 5.
- A forced 14-bit DCG mode needs the keys `EnableSHDR=1`, `EnableHDRDCGMode=2` and `EnableDCGHDR=1`, else the driver crashes. Modes 31 and 32 do not need them.
- The driver crashed many times during these tests and restarted by itself. The phone keeps 32 crash records, so the older ones were overwritten.

**Tools**

- [probe/](probe/): test program, run as shell with `app_process`. It opens a camera, forces a sensor mode, saves the middle of a RAW frame and prints which values occur. `iso=100/1600` alternates the gain per frame. `probe/build.sh` builds it, [scripts/probe.sh](scripts/probe.sh) runs it. It sets vivo's key 40 to 1 while it runs and puts it back.
- [scripts/hdr50.py](scripts/hdr50.py): noise of two frames at two gains, gives the table in [Two frames at two gains](#two-frames-at-two-gains).
- [driver/exp_regs.py](driver/exp_regs.py): puts variants of a mode into other mode slots of the sensor file, so many can be tested with one driver restart. [scripts/exp.sh](scripts/exp.sh) loads them (`batch`, `load`), measures what the sensor sends (`csid`, read with [scripts/ev.py](scripts/ev.py)) and puts the normal files back (`expoff`).
- [driver/exp_gain.py](driver/exp_gain.py): the 16x gain correction for other mode numbers.
- Kernel measuring: `mount -t debugfs none /data/local/tmp/camprobe/dbg`, then write 755 to `camera/ife/ife_csid_debug` (0 = off). A reboot clears both.

### High Resolution in 14-bit 12.5 MP

Given up, because the user wants the highest resolution in High Resolution (2026-12-26, 04:58).

- **Build:** version with both app patches, 2026-12-26, 04:47 to 04:51.
- **Crash records:** none new.

| Photo | 14 mm | 35 mm | 85 mm |
|---|---|---|---|
| RAW, ISO 250, 1/50 s (the case that crashed on 2026-12-25) | DNG 4096x3072, black 1024, white 16368, JPG 8192x6144 | same, sensor mode 25 | not taken |
| RAW, auto, dim | same, ISO 2918 | same, ISO 2714 | DNG 4080x3072, ISO 12328, JPG 8160x6144 |
| JPG only, light on | 8192x6144, ISO 200 or so | 8192x6144, ISO 234 | 8160x6144, ISO 12333 (light went off by itself) |
| RAW, default resolution | DNG as above, JPG 4096x3072 | same | not taken |

Are the DNGs the sensor's own data (`rawdirect.py`, dim scene)? Noise shared with the next pixel of the same colour, 0 is none:

| DNG | Different codes | Step | Next pixel | Next row |
|---|---|---|---|---|
| 14 mm, High Resolution / default | 891 / 889 | 1 | 0.13 / 0.14 | 0.09 / 0.10 |
| 35 mm, High Resolution / default | 955 / 951 | 1 | 0.05 / 0.05 | 0.05 / 0.06 |
| 85 mm, High Resolution | 211 | 2 | 0.01 | 0.01 |

JPG with the light on, against stock's real 50 MP photo: same framing, mean red, green and blue of the whole photo between 7 % lower and 1 % higher. Focused on the printed text by tapping, small print is about as readable on 14 and 35 mm, with much less noise. Without tapping, the new version focused on the paper under the focus point (its edge is sharp), stock on the box behind it, so the photos without tapping cannot be compared for detail. Only this scene was compared.

### Full height in Video "Wide"

Tried on 2026-12-25, 20:27 to 20:38, and removed. The selection rule chose vivo's 4:3 modes 19 (14 mm) and 20 (35 mm). With automatic video HDR on, the stream stalled, because the session expects two exposures per frame and these modes have one. With video HDR switched off by a hook in the app, the camera service crashed while building a pipeline (`CamX::CNodeImpl::Initialize`, index out of bounds). The cause was not found. Ideas for a next step are in [Open work](#on-hold-or-for-later).

## Rules for working on the phone

- **Never write to system or vendor partitions or flash anything.** The bootloader is locked and the phone could stop booting. Use bind mounts only.
- Do not use `mount -o remount,bind,ro`. On this phone it targeted all of `/data`.
- **Read `dumpsys media.camera` to the end.** Cutting its output short (`head`, `grep -q`, `grep -m1`) kills the camera service.
- **A notification can pop up over the top of the screen** and take a tap meant for the flash button (happened 2027-01-01). Before a tap above y 400 check that none has arrived in the last 15 s: `notification_alert` in `logcat -b events`.
- **Only tap when the camera app is in front.** Use `tap` and `snap` from [lab.sh](scripts/lab.sh), which check before every tap. `depth_lib.sh`, `pshot.sh` and `test_lib.sh` tap without checking.
- Files in `/data/local/tmp` dated 01:52 belong to the KernelSU loader. Leave them.
- Add every photo or video a test makes to `bitdepth/mine.txt`. Delete only files listed there. The camera folder holds over 17,000 of the user's own files.
- After an OTA or camera update, every offset has to be found again. The guide PDF in `rawr-dcg14-notes/` is for build 17.2.14.3 and its patches do not fit this one.

**Driver logging,** for debugging only:

```sh
setprop persist.sys.log.ctrl yes; setprop persist.sys.camera.log yes; stop hal_cameralog_default; start hal_cameralog_default
# logs appear in /data/bbklog/camera_log
# to undo: persist.sys.log.ctrl=no, and clear persist.sys.camera.log and persist.vendor.camera.log
```

## Building and testing

Run from this folder in Git Bash. `adb` and Python are in the neighbouring project, `../rawr-x200u/.rawr-tools`, so that folder has to stay there (it was in `../rawr-app` until 2026-12-26, 18:07). Python always goes through `../rawr-x200u/.rawr-tools/uv/uv.exe`.

### Git

Remote `origin` is https://github.com/ashsii/x200u-camera-mod, which is public. [.gitignore](.gitignore) ignores everything except our own sources and documents. vivo's app and driver files (also patched ones), photos, videos, app settings and the guide in `rawr-dcg14-notes/` with its two scripts (`driver/hal_patcher.py`, `driver/chromatix_patcher.py`) never go there, so the repository alone cannot build the mod: the stock files have to be pulled from the phone.

### Build and deploy

```sh
U="../rawr-x200u/.rawr-tools/uv/uv.exe run --no-project --with unicorn --with capstone --with pyelftools python -X utf8"
$U driver/gain_patcher.py driver/work/sens driver/stage/camera   # build one patch into driver/stage
$U driver/test_gain.py                                           # emulate it against the stock library
../rawr-x200u/.rawr-tools/uv/uv.exe run --no-project --with keystone-engine python driver/iq_patcher.py driver/work/iq driver/work/iq/out   # then copy the three files to driver/stage
$U selector/patch_selector.py dcg14/stock/etc/PD2454.json driver/stage/etc/PD2454.json
../rawr-x200u/.rawr-tools/uv/uv.exe run --no-project --with keystone-engine python driver/vas_patcher.py driver/work/vas/libvivo.vas.adapter.vcf.so driver/stage/libvivo.vas.adapter.vcf.so 0x12ee00
$U driver/black_patcher.py driver/work/tuned driver/stage/camera   # black level of the added modes, checks its input
$U driver/tune_patcher.py driver/work/tunelibs driver/stage; $U driver/test_tune.py driver/work/tunelibs driver/stage
(cd .. && bash x200u-camera-mod/driver/front/build.sh)            # libvcf_features.so (front RAW); test: driver/front/test_sort.py
K="../rawr-x200u/.rawr-tools/uv/uv.exe run --no-project --with keystone-engine --with capstone --with pyelftools python"
$K driver/frontlog_patcher.py override|gs|rtpp|rtmcx <in> <out>   # LOG pipeline for the front camera
../rawr-x200u/.rawr-tools/uv/uv.exe run --no-project --with numpy python driver/fronttune_patcher.py driver/work/tuned/com.qti.tuned.pd2454_s5kjn1.bin driver/work/tuned/com.qti.tuned.pd2454_imx06c.bin driver/stage/camera/com.qti.tuned.pd2454_s5kjn1.bin
$K driver/loglut_patcher.py driver/work/loglut driver/work/loglut/out   # then copy both files to driver/stage
$U driver/test_loglut.py driver/work/loglut/liblog_lut.so driver/work/loglut/out/liblog_lut.so driver/work/loglut/Log_LUT.txt   # the table loop, stock against patched
bash app/build.sh                                                # rebuild the app, about 1 minute. Copy it to the phone only when the last line with the checksum is there: a half-written file crashes the camera
bash deploy.sh          # copy driver files, audio.sh, mount.sh and targets.txt to the phone; "deploy.sh app" also copies the app
```

`deploy.sh` does not mount, but it stops the camera app, so do not run it during a test. Run `mount.sh on` afterwards. To remove a file from `targets.txt`, run `mount.sh off driver` first, while the old list is still on the phone.

### Sound tests

The app writes `files/x200u_audio/params` again at each start, so change the values in `shared_prefs/x200u_camera_mod_iq.xml` while the app is closed, or on the page. Compare clips only with a clip without equalizer from the same minutes, because the room noise changes. The measuring scripts (noise spectrum, CPU time) were temporary and are not in this folder.

### Scripts

The tap places in the scripts were changed on 2027-01-01 to the [new layout](#layout-of-the-43-modes) (shutter y 2122, zoom bar 1797, exposure settings 1965, dials 1856). They do not fit older builds or the stock app. Only `front.sh` and the helpers it loads were used since.

The scripts used for tests. `scripts/` also holds smaller helpers for disassembly, sensor files and logs that are not described here. Scripts for the removed merge are in [Tests of the merge](#tests-of-the-merge) and [Register tests on 14 mm](#register-tests-on-14-mm).

**Functions to load with `source`**

| Script | Use |
|---|---|
| `scripts/hr.sh` | Functions for High Resolution: `hron`, `hroff`, `pick` (tap a menu item by name), `ui` (what is on screen), `hrshot <label> <zoom x>` (one photo, pulls the files, lists crashes). Also `res def` and `res hr` (switch the resolution and check with the sensor mode that it took), `wbset` and `wbset auto` (fixed white balance and back) and `lens 14`, `35` or `85` |
| `scripts/front.sh` | Functions for the front camera (loads the other scripts itself): `bld` builds the app, puts it on the phone and opens the camera, `tofront` taps the button and fetches the driver log, `cams` lists the open cameras with their streams, `lev` gives the brightness of screenshots ([lev.py](scripts/lev.py)), `flog`, `shotf`, `dlogon`, `dlogoff` |
| `scripts/border.sh` | Functions for the red border: `bshot <label> [seconds] [commands]` records a clip with screenshots before, during and after, `bset` taps the switch in the settings, `pv` and `pp` go to Pro video and Pro photo, `blog` prints the log lines. Source it after `lab.sh`, `hr.sh` and `fmt.sh` |
| `scripts/fmt.sh` | Functions for the photo formats: `fmt both`, `raw` or `jpg` picks one in the menu, `fshot <label> [seconds] [taps]` takes photos and counts the new DNG and JPG files, `galbtn` prints the file the gallery button opens, `fquick` taps it right after the shutter. Source it after `lab.sh` and `hr.sh` |

**Take photos**

| Script | Use |
|---|---|
| `scripts/shot.sh <zoom x>...` | Pro photo with each zoom button (427, 526, 650), reports sensor mode and crashes |
| `scripts/hires.sh <zoom x>...` | High Resolution photo with each zoom button, reports sensor mode and crashes |

**Record video**

| Script | Use |
|---|---|
| `scripts/matrix.sh "4k 60 35 still"...` | Pro video at each resolution, frame rate and lens |
| `scripts/vid.sh <label> [still]` | One clip with the current settings |
| `scripts/long.sh <label> <seconds>` | One long clip, lists dropped frames. Check the size it prints: a tap on 4K sometimes does not register |
| `scripts/iqui.sh <digits>` | Sets the LOG switches through the app's settings page |
| `scripts/iqclip.sh <digits>...` | One clip per switch setting (see [Image processing switches](#image-processing-switches-in-log)) |
| `scripts/iqflags.sh <label>` | One clip, then which image processing stages the driver had on. Needs driver logging. The finished script itself has not been run |
| `scripts/iqnow.sh` | Runs on the phone: which steps the driver ran in the last seconds. Needs driver logging |

**Read DNG and JPG files**

| Script | Use |
|---|---|
| `scripts/dnglev.py <dng>...` | Size, levels, ISO, BaselineExposure and data range of DNG files. Run it on every new kind of RAW photo: it marks a broken BaselineExposure |
| `scripts/dngfix.py [--check] <dng or folder>...` | Finds and repairs front DNGs that are black in Lightroom (taken before 2027-01-01) |
| `scripts/dngblack.py <dng>...` | Black level per colour, levels and white balance of DNG files |
| `scripts/hrinfo.py`, `scripts/hrcmp.py` | Size, levels, ISO of DNG and JPG files. Detail and brightness of several JPGs side by side |
| `scripts/rawdirect.py <dng>...` | Which codes a DNG uses and how much noise neighbouring pixels share |
| `scripts/lin.py`, `scripts/dng_depth.py` | Light level and real bit depth of DNG files |
| `scripts/black.py <stock.dng> <mod.dng>` | Black level offset, from two shots of the same scene |
| `scripts/jlin.py` | Brightness, ISO and shutter of JPG files |

**Read video files**

| Script | Use |
|---|---|
| `scripts/vcmp.sh <out.png> <video>...` | Frames of several clips side by side, with brightness |
| `scripts/fov.py <photo> <video>...` | Share of the photo that a video covers |
| `scripts/iqstat.py <video>...` | Noise, detail, corner brightness, frame gaps and bitrate of these clips |
| `scripts/geom.sh <reference> <video>...` | Lens distortion of a video against an uncorrected photo or clip |
| `scripts/noise.py <video>...` | Noise of a static clip: how much it repeats from frame to frame and pixel to pixel |
| `scripts/noisetex.py <dng> <video>...` | Noise texture of videos against an unfiltered RAW photo |

**Compare colours**

| Script | Use |
|---|---|
| `scripts/tintcmp.py <High Resolution.png> <screenshot.png>...` | Colour of a preview against the High Resolution preview of the same scene, for four brightness groups (1.00 = same) |
| `scripts/tint.py`, `scripts/patch_wb.py` | Colour of screenshots and JPGs by brightness, and at fixed places of the test scene |

**Read driver and tuning files**

| Script | Use |
|---|---|
| `scripts/whichlib.py` | Which copy of a driver function the running camera uses |
| `scripts/tunemod.py`, `scripts/blacktab.py` | Versions of a module in a tuning file, and the black level per sensor mode and gain |
| `scripts/strs.py` | Text search in program files |

## Test results

### 4032x3024 video at 1:1, trial, 2027-01-02, 02:24 to 04:33

Dark room, lit photo in front of the phone. "1:1" means that the driver log shows both scale ratios as 1.000000 and a crop of 4032x3024.

| Case | Result |
|---|---|
| LOG on, 30 fps, 14 / 35 / 85 mm, and 24 fps on 85 mm | exactly 1:1 |
| LOG on, 4K60, 85 / 35 / 14 mm | exactly 1:1, 60.00 / 60.04 / 60.04 fps, 4 / 4 / 6 single frames missing of about 195 (dark, as before) |
| LOG off, 30 fps, 14 / 35 / 85 mm | exactly 1:1 |
| LOG off, 4K60 with lens switches, 40.7 s | exactly 1:1, 2,447 frames, none missing |
| LOG off, 4K60 with a photo while recording, 85 / 35 / 14 mm | 60.00 / 60.04 / 60.04 fps, none missing, photos 3024x4032 saved. Before the fix: `tombstone_09` |
| The same at 4K50 and 4K25, 85 mm | 50.00 and 25.00 fps, none missing, photos saved |
| The same at 4K30, 85 mm | photo saved, 1 of 112 frames missing (driver log on) |
| 1080p30 and 1080p60 on 85 mm, 1080p60 on 14 mm, with a photo | 30.00 / 59.74 / 60.04 fps, none missing, 1920x1440 |
| 85 mm, LOG off, 4K30, installed against new | brightness 90.1 / 90.0, noise 1.25 / 1.17 |
| Front, 4K30, LOG on and off | exactly 1:1, mode 7 |
| Front, LOG off, brightness | installed 87.9, without the copied tuning 95.3, final 89.1 to 90.8, same look, focus sharp |
| Front, LOG on, 24 and 25 fps | 24.00 and 24.94 fps, none missing |
| Front, LOG on, 60 fps | 16:9, 3840x2160, 41 of about 222 frames missing. Same path as the installed version, **not compared with it** |
| **Front, LOG on, 30 fps, first clip after a switch to the front** | final tuning with the driver log on: 0, 9, 9, 0, 5 frames missing. Installed version: 0, 0, 1, 0. Later clips: 0 of about 171, three times. **Open** |
| Front, automatic exposure in LOG, dim room | installed ISO 3772 at 1/50 s, final about ISO 4000 at 1/33 s |

Photos, new against installed. Made before the last change of the front tuning file and of `com.qti.feature2.gs.sm8750.so`, so a short repeat is open:

| RAW photo | Light | Noise |
|---|---|---|
| 14 / 35 / 85 mm / front | 1.014 / 1.003 / 0.995 / 1.016 | 0.99 to 1.00 |
| High Resolution, 35 / 85 mm | 1.002 / 1.004 | 0.994 / 1.000 |

Sizes, black and white level are the same, 50 MP works on all four cameras, RAW+JPG saves both files.

**Faults during the tests:** camera service crashes `tombstone_08` (03:15:25) and `tombstone_09` (03:27:19), both fixed. The camera app quit at 03:08:37 (first front mode, fixed) and at 03:59:14 ("getCameraIdList error": my test started the app while the camera driver was restarting). No crash after that.

**On the computer, 10:48:** all 17 files built again from the sources, identical to the tested set. `test_gain.py`, `test_pdaf.py` and `test_tune.py` (6,901 cases) pass.

### 85 mm at 60 fps with 3024 rows, 2027-01-02, 01:43 to 02:01

Old = sensor files with 3072 rows, new = 3024 rows. First tested on a temporary mount, then installed. "Dark" is a black scene under the phone at ISO 12800, "photo" is a printed photo 40 cm away with the video light on, placed by the user.

**Frame rate**

| Clip | Old | New |
|---|---|---|
| LOG, 60 fps, 1/125, dark | 58.52 fps, 8 missing in 4.7 s (2027-01-01) | 60.00 fps, 10 missing in 5.7 s |
| LOG, 60 fps, automatic shutter, dark | 58.52 fps, 7 missing in 6.7 s | 60.00 fps, 8 missing in 6.7 s |
| LOG, 60 fps, photo | 58.51 fps, 1 missing in 4.7 s | 60.00 fps, 0 missing in 4.7 s |
| LOG, 60 fps, photo, long | not recorded | 60.00 fps, 3 missing in 19.7 s, all other frames 16.57 to 16.77 ms apart |
| LOG, 50 fps, dark | 50.00 fps, 5 missing in 3.7 s (2027-01-01) | 50.00 fps, 6 missing in 4.7 s |
| LOG off, 60 fps, dark | 58.52 fps, 0 missing in 5.7 s | 60.00 fps, 0 missing in 5.7 s |
| LOG off, 60 fps, photo | 58.52 fps, 0 missing in 3.7 s | 60.00 fps, 2 missing in 3.7 s |
| LOG, 60 fps, after installing, dark | | 60.00 fps, 9 missing in 3.7 s |

LOG drops more frames in the dark than in light, with both versions. That is the separate item in [Open work](#to-do).

**Picture**

| Check | Result |
|---|---|
| Size of the file | 4080x3072, no black bars, not stretched |
| Crop, from the fixed pattern and from the photo | LOG on 1.0157 in both directions, LOG off 1.004, centred within 2.3 pixels |
| Brightness, photo | LOG on 1.000, LOG off 0.992 of the old one |
| Noise from frame to frame, middle, photo | LOG on 7.06 (old 8.43, 10-bit values), LOG off 1.30 (old 1.34) |
| Noise from frame to frame, middle, dark | LOG on 14.57 (old 14.19), LOG off 0.33 (old 0.34) |
| Detail, finest to coarse, against the old picture at the same size | LOG on 0.77, 0.86, 0.96, 0.99. LOG off 0.99, 1.00, 1.02, 1.01 |
| Focus by tap on the photo | LOG on 2.227, LOG off 2.216 dioptres (old 2.221 and 2.217), sharp |
| Photo while recording | LOG off saved at 4080x3072. LOG on refused by the app, as before |
| Other modes | 30 fps on 85 mm in mode 23 with 3072 rows. 14 and 35 mm in their usual mode, 4096x3072 |
| Crash records | none new (newest `tombstone_07`) |

Real touches on the screen were logged during the tests, none fell into a measurement listed here.

### Back camera flash always starts off, 2027-01-01, 22:26 to 22:39

- **Build:** app 898c541c. Dim room, the user's settings (one-tap flash on), unless stated. "Stored" is the value in the app's settings file, "driver" is the flash mode in `dumpsys media.camera`.
- **Crash records:** none new, 32 before and after, newest `tombstone_07`. The app itself crashed twice (22:34:38, 22:36:07), see the last rows.

| Test | Result |
|---|---|
| On, photo, 14 mm: always on, home, back | stored 3 to 0, driver TORCH to OFF, button shows off |
| On, photo: always on, app killed, started again | stored 3 after the kill, 0 after the start, driver OFF |
| On, photo: always on, gallery, back | stored 0, driver OFF |
| On, photo: always on, settings pages, back | stays on. Driver OFF while the settings are open, TORCH after |
| On, photo: Auto from vivo's menu, home, back | stored 2 to 0, driver OFF |
| On, video: light on, home, back | stored 3 to 0, driver OFF, button shows off |
| On, 85 mm: always on, home, back, tap again | off after coming back, the tap turns it on again |
| On: always on at 14 mm, to 85 mm (forced off by vivo), home, back, to 14 mm | stays off |
| Lens change 14 to 35 mm | keeps the flash, as before |
| Off, photo: settings closed, home and back, app killed and started | stays on each time (stored 3, TORCH) |
| Off, video: home and back | stays on |
| Off: photo to video | goes off, as before |
| Front, Flash mode on, home and back | stays on, as before |
| "Restore defaults" | the switch goes from off to on, one-tap flash goes off |
| Front to rear about 5 s after "Restore defaults" on the front | **the app crashed**, 2 of 2 times, see [To do](#to-do) |
| Front to rear and back with default settings, 3 times, and once with the user's settings (7.5 s) | no crash |

**Side effect:** at 22:37:57 a test tap on the flash button hit a message notification of Instagram that had just appeared there. The chat was open for about 10 s. See [the rules](#rules-for-working-on-the-phone).

**Cleaned up at 22:40:** no photo or video was taken (17,042 files in the camera folder, as before). App settings put back from `/data/adb/x200u-camera-mod/debug/prefs_0101d` and compared. "Restore defaults" also changes `camera_vivo_data.xml`, so that file was put back too.

**Not tested:** switching the screen off (the phone could have locked), leaving during a recording, the lock screen camera, "Turn on" from the menu.

### Layout of the 4:3 modes, 2027-01-01, 21:45 to 22:24

- **Builds:** be55fa45 (first approach, results no longer count), 990822e3, 1be94646, c1f5eeff, 6073c635, 898c541c (now), and the test build 7be8dadb (6073c635 with a simulated tilt). From 1be94646 on they differ only in the zoom dial, the button "Filters", the metering symbols and the height of the front button, so results from there on still count.
- **Crash records:** none new, 32 before and after every build, newest `tombstone_07`. The app itself crashed twice at the start at 22:15:48, because a test build was copied to the phone before it was completely written. With the complete file it did not.

| Test | Build | Result |
|---|---|---|
| Rear, 14 mm, LOG 4K60: before, during, after recording, pause | 990822e3, 1be94646 | pass, no control on the picture, nothing moves, red border around the new picture |
| Dials EV, ISO, shutter, WB, focus, metering: opened and turned | 1be94646 | pass, all below the picture, with the value and the focus mark |
| Colour temperature and tone | 990822e3: on the picture. 1be94646 | pass, below the picture, tight above the symbols |
| ISO and WB dial opened and turned during a recording | 1be94646 | pass |
| Focus mark: set, moved away, jumped back with the arrow | 1be94646 | pass |
| Round zoom dial by dragging the zoom bar | 1be94646: on the picture. c1f5eeff | pass, below the picture, photo and video |
| Metering symbols: a tap selects | c1f5eeff: missed by 8 pixels. 6073c635 | pass |
| Front, LOG 4K30, with recording; photo | 1be94646 | pass |
| Front, 30 to 60 fps and back | 6073c635 | pass, the picture changes its shape, the controls stay |
| Front, Flash mode | 6073c635 | pass, the light area follows |
| Photo 1:1, 4:3, 16:9, Full, the ISO dial in 1:1 and 16:9 | 1be94646 | pass |
| Strip with colour styles | 1be94646 | opens on the picture, as on stock |
| Rear 4K120 (16:9), with recording | 6073c635 | pass, the lower edge of the picture and the red border run behind the shutter button |
| Focus by tap, compared with the region sent to the driver | 6073c635 | pass: (200, 400) gives the middle 488 / 2502, calculated 489 / 2503. (880, 1500) gives 3617 / 567, calculated 3618 / 569 |
| Focus by tap 68 pixels above the lower edge of the picture | 1be94646 | pass (not possible on stock) |
| Photo and video asked for by another app | 6073c635 | pass, vivo's layout moved up with the picture |
| Size of the clips | all | 4080 x 3072 in open gate, 3840 x 2160 at 120 fps |
| Grid and level, photo and video | 6073c635 | pass, in the middle of the picture |
| 85 mm, photo | 6073c635 | pass |
| 8K at 30 fps, tap in the middle of the picture | 6073c635: switched to the front camera. 898c541c | pass, focuses |
| 8K: recording, to the front and back with the front button | 898c541c | pass |
| Simulated tilt of 90 and 270 degrees, LOG 4K60: recording time | 7be8dadb | pass, its middle at about 950, the middle of the picture is 948 (before: about 1188, picture 1032) |
| The same: zoom bar, exposure settings, ISO dial, photo and video, during a recording | 7be8dadb | pass |
| The same: colour temperature | 7be8dadb | the turned value ("4000K") reaches about 130 pixels into the picture while the sliders are open |

**Cleaned up at 22:24:** my 12 test files deleted (17,042 files in the camera folder, as before), app settings put back from `bitdepth/prefs_0101c` and compared value by value: of 308 only the time of the last start differs.

**Not tested:** 240 fps, 1080p, 35 mm, histogram and waveform, interval shooting, bracketing, the phone really tilted, TalkBack. The pictures in the clips were not looked at, only their size.

### Direction of the front button, 2027-01-01, 21:17 to 21:28

- **Build:** app c2c2ba6d. The tests ran on two test builds, the old code (7396e91e) and the new code (26933209), both with a simulated tilt: a property replaces the angle of the orientation sensor, and only while vivo has that sensor switched on. The time was measured with a third build (9ffa7d2d). The simulation and the measurement are not in the final build.
- **Crash records:** none new. The newest, `tombstone_05` to `07`, are from Adobe Lightroom on the phone (16:21 to 16:25, while it read a video frame), before these tests.

| Test | Old code | New code |
|---|---|---|
| lock screen camera at 90 degrees, closed, then the normal camera at 0 in the same process | **button on its side, the others upright** | upright |
| then turned to 90 and back to 0 | right again | right |
| 12 steps: photo and video, front and rear, switched at 0, 90 and 270 degrees | 12 of 12 right | 12 of 12 right |
| home and back, new screen while the old one still existed, new process, camera opened sideways | right (did not show the fault) | not tested |
| taps on the front button at 90, 180 and 270 degrees, at its left and right edge (x = 365 and 408), and back to 1.5x | not tested | 6 of 6 each |
| screen recording of a turn to 90 degrees and back | not recorded | same angle as vivo's buttons in all 40 pictures looked at |

| Time of the check per redraw | Mean | Longest |
|---|---|---|
| rear photo, front photo and front video, 300 redraws in 35.2 s | 0.021 ms | 0.269 ms |
| with swipes over the controls, 300 redraws in 14.8 s | 0.024 ms | 0.313 ms |
| the same, 300 redraws in 9.7 s | 0.011 ms | 0.099 ms |

The first two attempts at showing the fault failed, because the simulated tilt kept running while the camera was in the background. The real sensor is off then.

**Not tested:** the phone really tilted, the camera opened while the phone is locked.

### Black front photos, 2027-01-01, 20:38 to 20:57

- **Build:** app e043472d (before it b865c6b9 and 1d18b35a, which already fixed the brightness but not the second ISO field).
- **Conditions:** brightness from Photoshop 2026, which uses the same RAW engine as Lightroom, 0 to 255. Lightroom itself was not opened.
- **Crash records:** none new.

| Test | Result |
|---|---|
| all DNGs on the phone since 2026-12-25 (336 readable) | broken: 6 of 6 summed front photos (5 from 2026-12-30, 19:20, 1 from 2026-12-31, 20:08). Broken among the other 330: none |
| my own front test photos of 2026-12-26 and 27 (on the PC) | all 50 MP and summed ones broken, except one faulty test shot (fhr). 12.5 MP ones fine |
| 192006 and 200845 in Photoshop, original | mean 0.0, brightest 0 |
| the same, repaired | mean 133.0 and 56.4, brightest 255 |
| new, ISO 200 by hand, summed | driver boost 0, now 100. BaselineExposure 0.00, both ISO fields 200. Photoshop mean 76.1 |
| new, automatic ISO with 4 s shutter, summed (ISO 140) | 0.00, ISO 140 |
| new, High Resolution, automatic, ISO 11866 | boost 0, now 368. BaselineExposure 1.87. Photoshop mean 128.3 |
| new, 12.5 MP, automatic, ISO 12998, same scene | boost 406 from the driver, unchanged. 2.02. Photoshop mean 131.3 |
| new, rear 35 mm, ISO 12800 | boost 1600, unchanged, 3.99 |

**Not tested:** a selfie in daylight with automatic shutter, RAW+JPG with this build, 14 and 85 mm with this build (the change does nothing when the driver reports a boost).

### Audio page, 2026-12-27, 04:43 to 05:12

- **Build:** app 93ec3366 for the CPU times. The final build is 2d8dcba0 (05:05). Which build the other tests ran with was not noted.
- **Conditions:** Pro video 4K60 with LOG on, rear camera (lens not noted) unless stated, about 5 to 13 s per clip, room noise at night. Sound measured as the noise spectrum compared with clips without equalizer. From about 05:06 the room was louder (up to 10 dB at 3.5 to 5 kHz, with stock settings too), so later clips were compared with each other.
- **Crash records:** none new, the newest is still `tombstone_04`.

**Performance of the equalizer** (CPU time of all threads of `audioserver` over 10 s while recording, percent of one of the 8 cores):

| Equalizer | CPU | Frames with a gap over 25 ms |
|---|---|---|
| off, 3 clips | 10.88, 10.79, 10.80 (mean 10.82) | 2, 0, 0 of about 780 |
| on, +12 -12 +12 -12 +12, 3 clips | 11.13, 10.85, 11.48 (mean 11.15) | 0, 0, 2 |
| on, all +12 | 11.27 | 1 |
| on, +6 +4 0 +3 +5 | 11.32 | 0 |

So it costs about 0.3 % of one core. Dropped frames show no difference: at most 2 per clip with and without it. In 8 more clips (4 off, 4 on, about 650 frames each) there was no gap. In 9 clips with a single band raised or lowered, 2 had one gap of 33 ms. A first CPU measurement was wrong (32-bit overflow in the phone's shell) and is not used. The watcher used 0.03 s of CPU in 25 minutes, plus about 0.1 s for each change.

**Functions**

| Test | Result |
|---|---|
| Curve on the page against recordings, 30 Hz to 5 kHz | mean error (rms) 0.5 to 0.6 dB for +12 -12 +12 -12 +12 (3 clips), 0.4 for all +12 (total volume -19 dB), 0.7 for +6 +4 0 +3 +5 |
| The same above 5 kHz | up to 6 dB less reduction than calculated at 7 and 9 kHz. The room noise is very weak there; probably noise added after the equalizer |
| Equalizer on with all bands at 0 | same as stock (within 1 dB) |
| Change on the page, next recording in the same session | used at once (equalizer on, then flat) |
| Lock at 48, then drag the bar, before and during a recording | bar stays, 48 is sent |
| Unlock, drag the bar | moves again (48 to 70) |
| Front camera, bass +12, 3 kHz -7 | the phone uses the same mode 7. Total volume and curve roughly as on the page; only one clip, without a front clip to compare with |
| Wind noise reduction off | the phone's file changes. No clear difference in still air (one of 4 clips had 3 to 4 dB more at 200 Hz) |
| "Restore defaults" | all audio settings back, sound file identical to stock |
| `mount.sh off audio`, then `on` for everything | stock file back and watcher gone; then 31 of 31 files and 1 watcher |

**Failed on the way:** the first version assumed QFactor = 100 x Q and normal second-order shelves, which made the middle bands twice as wide as drawn (up to 8 dB off). The black parts of the switches were grey until `setNightMode(0)`.

**Not tested:** real wind; loud sound (that the equalizer cannot clip is calculated from the curve, not recorded); headset, Bluetooth and USB microphones; the page in landscape.

### Flash mode with a light top bar, 2026-12-27, 04:20 to 04:27

- **Build:** app 1e7ac3b3 (before it 4d9f9c18 and de2faeb5, each with one fault, see the table). Only `Flash.java` changed, so the other results of the front camera stay valid.
- **Conditions:** brightness read from screenshots, 0 to 255.
- **Crash records:** none new.

| Test | Result |
|---|---|
| Pro photo and Pro video (LOG, 4:3) | pixel rows 0 to 99: 0. Top bar and area below the picture: 216. Picture 182 to 232 at the measured points. Icons in the top bar visible |
| recording, LOG 4K 30 fps, open gate (4d9f9c18) | recording time and level meter visible. File 4080x3072, 10-bit, 163 frames |
| resolution menu open | **4d9f9c18: the strip over the lens turned light (217).** Black strip added. **de2faeb5: strip 0, but the menu dark under a light bar.** 1e7ac3b3: strip 0, bar and menu light (about 250), text readable |
| RAW menu in Pro photo | the same, strip 0 |
| 4K 60 fps (16:9) | strip 0, bar 216, below the picture 216 |
| leave the app and come back | still on, window brightness 1.0, same tones |
| RAW photo with Flash mode on | file saved. Content not looked at |
| Flash mode off, then rear camera | bars black, RAW menu dark as in stock, on front and rear |

The grey around the picture gives less light than the white before (216 instead of 255, about 70 %), but the top bar now adds some. The effect on the exposure was not measured.

**Not tested:** how much light gets into the lens with a screen protector, 24, 25 and 50 fps, the filter list and the exposure dials on the light ground with this build, the phone held sideways.

### Front camera, 2026-12-27, 03:30 to 04:12

- **Build:** final app 8ce64113, `com.qti.chi.override.so` 91bedd96. The app was rebuilt four times during the tests (e07a265d, b363203a, 74846501, 8ce64113); after the last two only the start, the lens bar, Flash mode, one clip and the flash with manual ISO were tested again. Those two builds change only the window brightness and the margins of the front lens bar.
- **Conditions:** dim room, phone lying on the desk, front camera towards the ceiling, rear cameras close to the desk.
- **Crash records:** one new in the whole run (`tombstone_04`), before the fix.

| Test | Result |
|---|---|
| start with the front camera, Pro video, LOG on as the last state | opens (before the fix: crash 4 of 4) |
| front LOG video to front photo and back | **first try: camera service crashed** (`tombstone_04`). After the fix 4 of 4 switches in a row, and all later ones, without a crash |
| rear LOG video, front LOG video, front photo | no crash |
| front LOG, 4K 30 fps, open gate | Main 10, 4080x3072, 124 frames, longest gap 33.4 ms |
| front LOG, 4K 24 fps, open gate | Main 10, 4080x3072, 76 frames, longest gap 41.8 ms |
| front LOG, 4K 60 fps | Main 10, 3840x2160, 198 frames, longest gap 16.8 ms |
| front LOG, 1080p 25 fps, open gate | Main 10, 1920x1440, 70 frames, longest gap 40.0 ms |
| the same with Flash mode on | 75 frames, longest gap 40.1 ms. Mean brightness 310.5 against 314.8 without (of 1023): the white layer is not in the file |
| front without LOG, 1080p 25 fps, open gate | Main (8 bits), 1920x1440, 74 frames, longest gap 40.2 ms |
| 10 bits real | each of the four values of the two lowest bits in 25 % of the pixels |
| LUT | not in the file |
| black, ISO 800, 1/8000 s, on the screen | front: LUT on 7.7, LUT off 19.0, LOG off 1.3 in all three colours. 35 mm: 10 and 24. At ISO 4919 the front is not neutral any more (R 33, G 28, B 35 with LUT off) |
| exposure in LOG | EV -1: ISO 4216 at 1/50 s, EV +0.7: ISO 7457 at 1/33 s. Lowest ISO on the dial 800 |
| RAW, automatic, with Flash mode on | 4080x3072, black 64, white 1023 (10-bit) |
| RAW, ISO 100, 4.3 s | 4080x3072, black 1024, white 16368, steps of 4, 1562 different values (12-bit) |
| RAW+JPG, default and High Resolution | 1 DNG and 1 JPG each, 12.5 and 50 MP, JPG neutral |
| Flash mode, video and photo (look changed since, see [Flash mode](#flash-mode-with-a-light-top-bar-2026-12-27-0420-to-0427)) | top bar dark, white below it, controls visible. ISO 5977 to 3979 (video) and 12800 to 10130 (photo) |
| Flash mode, leave the app and come back | **first: still on, but without full brightness.** Fixed, full brightness again |
| flash off after a switch | photo to video, video to photo, front to rear, rear to front: off each time, on both cameras |
| one-tap flash off / on | menu opens / one tap switches the steady light on and off (driver: TORCH, FIRED) |
| own exposure settings | front video ISO 800 and 1/125 s, front photo ISO 200, rear automatic and EV -0.7: each kept after switching and after closing the app |
| own default quality | front set to 1080p 25: front starts with that, rear stays at 4K 60 |
| rear, RAW | 14, 35 and 85 mm: 14-bit levels (1024 to 16368), 12.5 MP; High Resolution on 35 and 85 mm: 50 MP, 10-bit. 35 mm RAW+JPG saves both |
| rear, LOG 4K 60 fps, open gate | Main 10, 4080x3072, 197 frames, longest gap 16.7 ms |

**Not tested:** see [Open work](#not-tested).

### Front camera, 2026-12-26, 23:13 to 23:47

- **Build:** app a7949c45 unless noted. For the 50 MP frames the driver files and the app changed between the tests, final app aa3123b2.
- **Conditions:** dark room, phone lying on the desk.
- **Crash records:** none new in the tests from 23:21 on. Before the first row `tombstone_02`, see [History](#2026-12-26).

**First photos**

| Time | Test | Result |
|---|---|---|
| 23:13 | tap the button | live picture after 0.6 s, no crash |
| 23:13 | RAW photo, before the unpacking | **failed**: DNG all zeros |
| 23:16 | RAW photo, first with the unpacking | 4080x3072, black 64, white 1023, single code steps, noise in all four colours. Dark, because automatic exposure was stuck |
| 23:19 | idle pause on the front camera, then a tap | comes back on the front camera |
| 23:19 | front, then 1.5 in the bar | back on 35 mm after about 1.1 s. Starts the last rear lens first, then 35 mm |
| 23:21 | automatic exposure | works: ISO 7705 and 1/14 s |
| 23:22 | RAW+JPG | 1 DNG and 1 JPG. DNG: values 0 to 1023, 897 different ones. JPG: ISO 6448, 0.07 s, mirrored as stock does |
| 23:22 | JPG | 1 JPG, ISO 6772 |
| 23:23 | RAW, ISO 100 and 1/10 s set by hand | 1 DNG, its header says ISO 100 and 0.1 s |

No unfinished media entries in the last four.

**50 MP frames**

| Time | Test | Result |
|---|---|---|
| 23:25 | High Resolution, RAW | **failed**: the 12.5 MP frame in the corner of a 50 MP DNG, rest zeros. The sensor had not changed its mode |
| 23:27 | with the new rule in `PD2454.json` | 8160x6144, sensor mode 0 for the photo, then back to 1. Colours still in 2x2 groups |
| 23:31 | RAW+JPG | JPG purple with a mosaic |
| 23:38 | with the sorting | **failed**: not sorted. The size of the buffer was read before it was locked |
| 23:42 | High Resolution, RAW+JPG, ISO 400, 1/4 s | DNG 50 MP, black 64, white 1023, green/red 1.10, green/blue 2.19 (12.5 MP: 1.11 and 2.41). JPG 50 MP, neutral, sharp |
| 23:44 | default resolution, ISO 400, 1/4 s | **failed**: the app waited for a 50 MP DNG and saved nothing. The DNG data itself was right |
| 23:47 | the same with the hook in `CameraTarget` | DNG 4080x3072, black 1024, white 16368, 1496 different values in steps of 4, three quarters of them not possible with 10 bits. JPG 12.5 MP |
| 23:47 | default resolution, automatic (ISO 1502, 1/14 s) | 10-bit DNG, as planned, and JPG |

Blue is 10 % brighter relative to green in 50 MP frames than in 12.5 MP frames. It is in the sensor data, not from the sorting (the plain sums show it too).

### Red border while recording, 2026-12-26, 20:07 to 20:18

- **Build:** app 8a76147e (20:10). Driver files unchanged.
- **Conditions:** phone lying still. Checked on screenshots unless noted.
- **Crash records:** none new (`tombstone_01`, 05:44, is still the newest).

| Test | Result |
|---|---|
| Pro video LOG 4K60, 14 mm, before, during and after recording | border only during the recording, 9 pixels wide, on all four edges of the picture (columns 0 to 8 and 1071 to 1079, bottom rows 1743 to 1751; at the top the audio level and a button cover part of it) |
| The video file of that clip | one frame checked, no red at its edges |
| Pause, then resume | gone while paused, back after resuming |
| Lens change from 14 to 35 mm while recording | stays |
| Home key while recording, then back to the camera | gone |
| Pro video 1080p60, LOG off, grid lines on, photo taken while recording | stays, photo saved |
| Video asked for by another app (vivo's normal video mode) | border during the recording, gone on the review page |
| Switch off | no border, also after an app restart |
| Switch on again | border |
| "Restore defaults" | switch on |

**Dropped frames**, LOG 4K60, 14 mm, 12 s clips, recorded in the order on, off, off, on, on:

| Border | Frames | Gaps over 25 ms |
|---|---|---|
| on | 762, 763, 763 | one per clip, 50, 83 and 50 ms, 0.55 to 0.62 s after the start |
| off | 766, 763 | one per clip, 33 and 83 ms, 0.60 and 0.82 s after the start |

So the border makes no difference that these five clips can show. The gap near the start is there without it too. A photo while recording in LOG is refused by the app ("Not supported for Log"), as before.

**Not tested:** see [Open work](#not-tested).

### RAW+JPG, RAW and JPG in Pro photo, 2026-12-26, 19:07 to 19:46

- **Build:** app a8b15f70 (fifth build, 19:42). Driver files unchanged. The final build differs from the fourth only in keeping the JPG when there is no DNG, so only the rows marked final were repeated with it.
- **Conditions:** phone lying still in a dim room. Files were counted in the camera folder before and after each shot.
- **Crash records:** none new (`tombstone_01`, 05:44, is still the newest). No unfinished media entries where checked.

| Test | Build | New files |
|---|---|---|
| Version before the change, old "RAW" | - | 1 DNG, 1 JPG |
| RAW, default resolution, 14 mm, single shots | 1 to 4 | only DNGs |
| RAW, series of 3, 4 and 10 taps, 14 mm | 1 to 4 | 3, 4 and 10 DNGs |
| RAW, default resolution, 35 and 85 mm | 4, 3 | 1 DNG each |
| RAW, High Resolution, 14, 35 and 85 mm | 3 | 1 DNG each |
| RAW, 1 s and 4 s, 35 mm | 4 | 1 DNG each |
| RAW with bracketing (3 shots) | 4 | 3 DNGs |
| RAW with interval shooting, stopped after 9 s | 4 | 8 DNGs |
| RAW with flash "Turn on", 14 mm | 4 | 1 DNG, ISO 92 at 1/100 s (without flash ISO 5893 at 1/17 s), so it fired. The DNG's own flash tag says "off" |
| RAW, series of 3, 14 mm | **final** | 3 DNGs |
| RAW, format menu tapped right after the shutter | **final** | 1 DNG. The menu tap did not change the format |
| RAW+JPG, 14 mm | 1 to 4, **final** | 1 DNG and 1 JPG each time |
| JPG, default and High Resolution | 1, 4, **final** (default only) | 1 JPG each |
| Pro video LOG 4K60, 14 mm | **final** | 4080x3072 HEVC 10-bit, 140 frames, mode 5 (14-bit) |

- **DNG contents** (RAW, no JPG): 14 and 35 mm 4096x3072, 85 mm 4080x3072, black 1024, white 16368, so 14-bit as before. High Resolution 35 mm 8192x6144 and 85 mm 8160x6144, black 64, white 1023. The 14 mm High Resolution file was not read.
- **Photo without a DNG:** a test build that pretends the DNG is missing (fdfa127c) kept the JPG in 4 of 4 shots, and the gallery button opened it.
- **Gallery button:** opens the newest DNG after a single shot, a series, bracketing, 4 s, flash, a visit to Pro video, and an app restart. After RAW+JPG it opens the JPG, also after a restart.
- **Tap on the gallery button right after the shutter:** 0.1 s ignored, 0.3 s opens the new DNG. In High Resolution 0.3 and 1 s are ignored, 2 s opens it. RAW+JPG does the same in High Resolution, so this is how the app works.
- **Menu and button:** the menu shows RAW+JPG, RAW, JPG. The button changes with each choice, also directly between the two RAW formats. RAW stays selected after an app restart. "Restore defaults" gives JPG.

**Not tested:** the camera opened from the lock screen, the telephoto extender, a full memory, hand-held photos, bracketing and interval shooting in High Resolution.

### Green tint in low light, 2026-12-26, 18:03 to 18:50

- **Build:** tuning files 65029c07 (14 mm) and d40d983b (35 mm), installed 18:44. 25 files patched.
- **Conditions:** dim scene, phone lying still, Pro photo RAW. High Resolution (10-bit, one gain, vivo's own tuning) is the reference for the colours. This was the user's idea.
- **Crash records:** none new (`tombstone_01`, 05:44, is still the newest).
- **Earlier results this affects:** brightness and colour of previews and JPGs at default resolution on 14 and 35 mm at high ISO were measured with the wrong black level. Below, that is the almost dark scene at ISO 12800 under [Brightness fix](#brightness-fix-2026-12-25). It was not repeated. DNG results and results in normal light are not affected.

**Before the fix, 14 mm, auto white balance.** Green divided by the mean of red and blue in the preview, 1.00 is neutral:

| Shutter | Default resolution | High Resolution |
|---|---|---|
| 1/1000 s, ISO 12800 | 2.37 to 2.68 | 0.98 to 0.99 |
| 1/60 s, ISO 2151 | 0.95 | 0.95 |

At 1/250 s blue was already too low (4.05 % against 8.05 % in the middle tones). DNG black was 1024 within 0.5 code on every colour at 1/1000 and 1/8000 s.

**Cause confirmed:** with the default black level set to 1024 for a test, and nothing else changed, the value at 1/1000 s went from 2.37 to 1.03.

**Red and blue against High Resolution** (`tintcmp.py`, 1/1000 s, ISO 12800, white balance fixed to bulb, 1.00 = same colour). Four groups of picture parts, from 20-40 % to 80-100 % in order of brightness:

| Lens | Version | Red | Blue |
|---|---|---|---|
| 14 mm | before | 0.70 0.64 0.48 0.60 | 0.54 0.23 0.22 0.24 |
| 14 mm | first fix, 1027 for all colours | 1.47 1.36 1.19 1.04 | 1.15 0.68 0.63 0.83 |
| 14 mm | second fix, blue 1026 | 1.08 1.07 0.95 0.91 | 1.67 0.89 0.83 1.06 |
| 35 mm | before | 0.66 0.62 0.60 0.69 | 0.53 0.41 0.43 0.48 |
| 35 mm | first fix, 1027 for all colours | 1.13 0.99 0.92 0.94 | 0.99 0.75 0.78 0.81 |
| 35 mm | **installed** | 1.16 1.01 0.94 0.94 | 1.34 0.98 0.97 0.99 |
| 85 mm | not changed, no fix needed | 1.06 0.99 1.00 0.98 | 1.05 0.93 0.88 0.96 |

- Darkest parts, red green blue in % of full brightness, second fix: 14 mm 0.13 0.11 0.26 (High Resolution 0.13 0.13 0.13), 35 mm 0.20 0.10 0.27 (0.23 0.18 0.24).
- 85 mm was compared at ISO 3200 as shown on screen.

**With automatic white balance, as in normal use**, blue is boosted more. On 14 mm the second fix then had clearly blue shadows, so blue was raised from 1026 to 1027. Same measure, 1/1000 s, ISO 12800, 14 mm:

| Blue at high gain | Red | Blue | Darkest parts, R G B in % |
|---|---|---|---|
| 1026 (second fix) | 1.11 1.15 1.14 1.06 | 2.01 0.99 0.79 0.86 | 0.21 0.20 0.68 |
| **1027, installed** | 1.04 1.05 1.04 1.03 | 1.72 0.85 0.70 0.91 | 0.17 0.16 0.39 |
| 1027.5 | 1.05 1.05 1.05 1.05 | 1.07 0.60 0.51 0.80 | 0.18 0.16 0.25 |
| High Resolution | 1 | 1 | 0.20 0.19 0.22 |

1026.5 gave no valid picture (almost black, taken too early), 1028 was not measured. The High Resolution preview is about 1.5 times darker than the default one at the same manual settings here.

Other shutter speeds, automatic white balance. 14 mm with the second fix, 35 mm as installed:

| Lens | Shutter | Red | Blue |
|---|---|---|---|
| 14 mm | 1/250 s | 1.00 1.08 1.12 1.09 | 0.83 0.88 0.89 0.93 |
| 14 mm | 1/60 s | 0.98 1.03 1.04 1.04 | 0.97 0.96 0.95 0.95 |
| 35 mm | 1/1000 s | 1.03 1.09 1.05 1.06 | 1.13 1.01 0.93 0.98 |
| 35 mm | 1/250 s | 0.99 1.03 1.01 1.03 | 1.06 1.01 1.00 0.99 |
| 35 mm | 1/60 s | 1.00 1.01 1.01 1.02 | 0.99 0.97 0.98 0.97 |

**Saved photos** (green divided by the mean of red and blue, whole JPG; 14 mm with the second fix):

| Photo | Before | Fixed | High Resolution |
|---|---|---|---|
| 14 mm, 1/1000 s, ISO 12800 | 0.84, shadows black with red noise | 0.92, shadows visible, bluish | 0.57 (purple) |
| 35 mm, 1/1000 s, ISO 12800 | not taken | 1.08 | 0.56 (purple) |
| 14 mm, auto, 1/33 s, ISO 1223 and 1334 | not taken | 0.97 | 0.96 |
| 35 mm, auto, 1/33 s, ISO 1093 and 1090 | not taken | 1.00 | 1.00 |

**Other checks**

- DNGs are still 14-bit (black 1024, white 16368), High Resolution still 50 MP 10-bit (sensor modes 11 and 13).
- Installed version: modes 31, 25 and 39 open.
- Pro video LOG 4K60, 14 mm, second fix: mode 5, 4080x3072 HEVC 10-bit, 158 frames, 59.7 fps, longest gap 33 ms.
- Pro video LOG off 4K60, 1/1000 s, ISO 12800: 14 mm 1.03 (neutral), 35 mm **2.00 (green)**, see [Open work](#to-do).
- High Resolution itself with the first fixed files: 0.97 to 1.01 on 14 mm, 0.96 to 1.08 on 35 mm against before, so unchanged.
- The High Resolution JPG at 1/1000 s is itself purple (0.57 on the scale of the first table), so saved JPGs cannot be judged against it that far down.
- Not valid, not used: one High Resolution photo meant for 14 mm was 35 mm (zoom tap missed, used as 35 mm above), the first High Resolution screenshots (the menu tap missed, it was default resolution), one run at 1.5x instead of 0.6x, and the first comparisons of blue with auto white balance (it had started in the dark and settled on another value).

**Not tested:** with the installed 14 mm file: photos, 1/250 and 1/60 s. It differs from the second fix only in blue above gain 115, by 1 code. Also not tested: daylight, 85 mm photos, ISO between 1300 and 12800 with fixed settings, other apps.

### Single shots and the new name, 2026-12-26, 17:43 to 17:50

- **Build:** app d4eda5b0, `libvivo.vas.adapter.vcf.so` 7680ad9db7d80df9, `libcamxofehwl.so` fb30a37830aa573a, `libcamxhwlipedriver.so` 8607313fde206400, `libeis_process.so` bfea44a469707d05.
- **Conditions:** phone lying still.
- **Crash records:** none new (`tombstone_01` is still the newest).

| Photo, Pro, RAW | Lens, sensor mode | DNG |
|---|---|---|
| High Resolution, auto | 14 mm, 11 | 8192x6144, black 64, white 1023, ISO 441 |
| High Resolution, auto | 35 mm, 13 | 8192x6144, black 64, white 1023, ISO 290 |
| High Resolution, auto | 85 mm, 18 | 8160x6144, black 64, white 1023, ISO 740 |
| High Resolution, ISO 1600 | 35 mm, 13 | 8192x6144, white 1023 |
| High Resolution, flash "Turn on" | 35 mm, 13 (14 mm was meant, the tap missed) | 8192x6144, white 1023, ISO 74, fired |
| High Resolution, 2 s | 14 mm, 11 | 8192x6144, white 1023, file there about 2 s after the tap, so not taken twice |
| Default resolution, auto | 14 mm | 4096x3072, black 1024, white 16368, 14-bit |

- JPGs from the three auto photos are 8192x6144 and 8160x6144.
- Lens switches (`swvid`, 4 switches): no dark moment.
- Shutter press (`shvid`): the preview dims evenly to 25 % for 46 to 59 ms, in High Resolution (57 and 59 ms) and at default resolution (46 ms). That is the app's own shutter effect, the buttons on top stay lit. The earlier note that one shot has no dip at all was wrong.
- Pro video, 4K60 LOG, 14 mm: 4080x3072 HEVC 10-bit, sensor mode 5 (14-bit).
- LOG switches, set through the settings page: all on, noise 0.26, detail 62.6, corners 362 (centre 407), 7 dropped frames in 3.5 s. All off, noise 0.65, detail 17.1, corners 228 (centre 406), none dropped. So the switches reach the driver under the new property name. The dropped frames are the known LOG 4K60 limit.
- The user's saved switches (all seven off, optical on) came through the rename.
- Only Pro: Pro photo after a swipe and after a cold start.

**Not tested again after the rename:** single LOG switches, stabilisation switches, distortion correction (needs digital stabilisation), default resolution on 35 and 85 mm, flash on 14 and 85 mm. The code for these did not change, only names.

### Only Pro mode, 2026-12-26, 16:58 to 17:06

- **Build:** app ad4e74b6.
- **Conditions:** for the "Restore defaults" test the app settings were saved before and put back after (all 48 files identical).
- **Crash records:** none new.

| Test | Opens or stays in |
|---|---|
| Normal start | Pro photo |
| Swipe left, swipe right, swipe where the bar was | Pro photo |
| Button beside the shutter | Pro photo <-> Pro video |
| Start for video (`VIDEO_CAMERA`), request for Video mode | Pro video |
| Request for Night mode | Pro photo |
| Request for the front camera | the last used Pro mode, camera 4, no front camera |
| Lock screen camera (started with the phone unlocked), back from the home screen | the last used Pro mode |
| "Restore defaults", then a cold start | Pro photo |
| Photo for another app (`IMAGE_CAPTURE`) | vivo's Portrait and Photo modes, with Cancel, as intended |

A Pro video LOG clip was saved (4080x3072, 10-bit, 60 fps, 144 frames).

**Not tested:** taking a picture for a real other app, the camera button, and the lock screen camera with the phone really locked.

### High Resolution with RAW, 50 MP at every ISO, 2026-12-26, 05:05 to 05:09

- **Build:** one frame per photo, the way it works again since 17:39. Newer test: [Single shots](#single-shots-and-the-new-name-2026-12-26-1743-to-1750).
- **Conditions:** all DNGs 10-bit, black 64, white 1023.
- **Crash records:** none new.

| Photo | 14 mm | 35 mm | 85 mm |
|---|---|---|---|
| auto, dim, no flash | 8192x6144, ISO 3172 | 8192x6144, ISO 2247 | 8160x6144, ISO 3200, 1/10 s |
| ISO 250, slow shutter | 8192x6144, 0.38 s | 8192x6144, 0.27 s | not taken |
| flash | 8192x6144, ISO 208 | 8192x6144, ISO 115 | 8160x6144, ISO 442 |

Also checked: JPG only at ISO 2243 on 35 mm stays in the 12.5 MP mode as on stock (property 0). RAW at default resolution is still 14-bit (35 and 85 mm). Pro video LOG 4K60 opens in mode 5, a photo in Photo mode was saved. The DNG pixels were developed and looked at: right colours, fine print readable.

### Flash with RAW, 2026-12-26, 04:54 to 04:58

- **Build:** with the 12.5 MP version of High Resolution, which was given up. Newer results with flash: [50 MP at every ISO](#high-resolution-with-raw-50-mp-at-every-iso-2026-12-26-0505-to-0509), [Single shots](#single-shots-and-the-new-name-2026-12-26-1743-to-1750), and [the merge](#tests-of-the-merge).
- **Conditions:** "fired" is from the EXIF data.
- **Crash records:** no crash.

| Setting | 14 mm | 35 mm | 85 mm |
|---|---|---|---|
| Always on | ISO 366, light on | ISO 162, light on | ISO 638, fired |
| Turn on | ISO 212, picture brighter near the phone | ISO 124, picture brighter near the phone | ISO 2361, fired |
| Auto | not taken | ISO 123, fired | not taken |
| Turn on, default resolution | not taken | ISO 124, fired | not taken |

### Stabilisation in Pro video, 2026-12-26, 04:00 to 04:20

- **Conditions:** what the running camera is asked for (`dumpsys media.camera`, helper `stab` in `scripts/lab.sh`), phone lying still. 14, 35 and 85 mm gave the same values in every row that lists all three.
- **Crash records:** none new with the separate switches. Before that, at 04:03:11, the camera driver crashed with Rawr open (`tombstone_28`), see [Open work](#to-do).

**Before the change, 04:00 to 04:05**

| App and setting | Lenses checked | Optical | Digital |
|---|---|---|---|
| Pro video, LOG 4K60, Video stabilization off | 14, 35, 85 mm | off | off |
| Pro video, LOG 4K60, Video stabilization on | 14, 35, 85 mm | on | on |
| Pro photo, Photo stabilization on | 14, 35, 85 mm | on | off |
| Rawr 0.5.2.19, as opened | 14 mm | on | off |

**With the separate switches, 04:12 to 04:20.** Set by tapping the settings page, LOG 4K60 unless stated:

| Switches | Lenses checked | Optical | Digital |
|---|---|---|---|
| Both on | 14, 35, 85 mm | on | on |
| Optical on, digital off | 14, 35, 85 mm | on | off |
| Both off | 14, 35, 85 mm | off | off |
| Optical on, digital off: after an app restart, LOG off, 4K120, 8K30 | 14 mm | on | off |

| Test | Result |
|---|---|
| Digital on, optical off, digital on, digital off, optical off | saved and shown as 1/1, 0/0, 1/1, 1/0, 0/0 (optical/digital) |
| Values the camera is asked for, all three states | only the two stabilisation values differ |
| Clips on 85 mm, about 2.3 s each | 0 frame gaps in all three states, 4080x3072 10-bit |
| Framing, optical only against both off, 85 mm | same, 0.03 px shift, so no crop |
| Sensor mode with optical only, LOG 4K60, 14 mm | 5 (14-bit, 4096x3072), as before |
| Pro photo afterwards | optical on, digital off, as before |

**Not tested:** these are the requested modes. The movement of the lens itself was not measured: the driver log and the kernel log show no readable command to the lens stabiliser in any state, also not with both on. Handheld clips were not compared.

### Switches for the processing steps in LOG, 2026-12-25, 21:29 to 22:14

- **Conditions:** 4K60, LOG.
- **Crash records:** none new during these tests (`/data/tombstones`).

**Property set by hand, 21:29 to 21:55.** 14 mm, patched driver files. The driver log showed each of the steps 1 to 6 off when its digit was set.

| Setting | Noise, scene lit by the torch | Noise, dark scene | Remarks |
|---|---|---|---|
| all on (stock) | 0.74 | 1.84 | same noise in the next frame: 0.73 |
| RAW noise filter off | (1.76) | 2.63 | |
| within frames off | 1.05 | 2.76 | |
| across frames off | (1.87) | 1.00 | smoother alone, because the filter within frames gets stronger |
| extra pass off | 0.77 | 2.85 | |
| sharpening off | (1.75) | 1.95 | detail 45.4 to 19.3 |
| vignette correction off | not compared | 3.05 | corners 243 to 164 of 1023, no colour cast |
| all six off | 1.71 | 4.04 | same noise in the next frame: 0.43 |

Values in brackets come from clips with a drifting picture or other exposure and cannot be compared. The dark clips also vary between recordings, so small differences mean little. No picture faults seen. 0 to 2 frame gaps per 2.5 s clip, also with everything on.

Distortion, radial shift against an uncorrected clip, 14 mm (`geom.sh`):

| Clip | 1200 to 1500 px from centre | 1500 to 1800 px | 1800 to 2100 px |
|---|---|---|---|
| Stabilisation on, switch at stock | -11.3 | -21.3 | -39.0 |
| Stabilisation on, distortion correction off | -0.6 | -1.0 | -0.8 |

**Through the app's settings page, 22:03 to 22:14,** stabilisation on:

| Test | Result |
|---|---|
| All off, then all on, without leaving the app | driver log: steps 2 to 5 off, then on again |
| Distortion correction off, 14 mm | -1.7 px at 1500 to 1800 px, stock -21.3 |
| Property with distortion off: Pro LOG, Video, Photo, LOG off, Home | 1, 0, 0, 0, 0. Back to 1 when Pro LOG opens again |
| 35 mm, all on / all off | noise 1.08 / 1.37, corners 333 / 256, no frame gaps |
| 85 mm, all on / all off | noise 1.57 / 2.21, corners 401 / 301, no frame gaps, 58.5 fps as before |
| 4K30 on 14 mm and 1080p60 on 35 mm, all off | right size and sensor mode, no frame gaps |
| 30 s at 4K60 on 35 mm, all off / all on | 1 / 0 dropped frames |
| LOG off and Video, all switches off | driver log: all steps on. LOG off picture the same with switches on and off (noise 2.22 / 2.21, corners 286 / 286) |
| Pro photo RAW + JPG and Photo, all switches off | files written, no crash. Picture not compared |
| Sensor mode with all off | 14-bit on 35 and 85 mm (modes 5 and 12) |

### Image processing in Pro video, 2026-12-25, 21:00 to 21:15

- **Conditions:** 4K60, 14 mm, stabilisation off, dim scene. Read from the driver log (`FillStripingParams`) for every frame of the recorded stream.

| Stage | LOG, mod | LOG, stock | LOG off, mod |
|---|---|---|---|
| Spatial noise reduction (`anr`), 3 of 4 scales | on | on | on |
| Temporal noise reduction (`tf`), 3 of 4 scales, motion aligned | on | on | on |
| Extra noise reduction pass (`hnr`) | on | on | on |
| Sharpening (`asf34/35`) | on | on | on |
| Colour fringe correction (`cac`), chroma enhancement and suppression | on | on | on |
| Local tone mapping (`ltm20`) | off | off | on |
| Tone curve (`glut`) and 3D colour LUT (`lut`) | off | off | on |

- LOG at ISO 1000 has the same stages as at ISO 12800, plus `refine` on two scales. Its meaning is not known.
- With LOG on, IPE2 writes the file and IPE0 the preview. The preview also has `glut` on.
- The LOG curve is applied to the RAW frame on the GPU, before demosaicing and before noise reduction (vivo's node `NodePreviewRawLOG`, `liblog_lut.so`). Its code is a plain table lookup, without filtering.
- vivo's RAW denoiser (`libvivo_raw_nr*.so`) is on the phone but was not loaded with LOG on, and no RAW algorithm node ran with LOG off.
- A RAW stage (OFE3) runs before the LOG curve: defective pixel and green balance correction, **a RAW noise filter (`ABFBincorr`)**, lens shading (vignette) correction, white balance and colour fringe correction. All are on. The first version of this section missed the noise filter.
- The app requests noise reduction, edge and tone map mode FAST. Noise reduction comes from the setting `pref_noise_reduction`, which was on. The "Recording noise reduction" button in Video is for sound.

Effect on the noise of a static scene (`noise.py`, `noisetex.py`). Unfiltered noise does not repeat between frames.

| Clip | Same noise in the next frame | Same noise in the next pixel | Grain (8 = every pixel independent) |
|---|---|---|---|
| RAW photo, one green plane | not measured | 0.05 | 8.1 |
| RAW photo, plain demosaic | not measured | 0.45 | 5.1 |
| LOG, mod, ISO 12800 | 0.63 | 0.74 | 3.5 |
| LOG, stock, ISO 12800 | 0.61 | 0.80 | 2.9 |
| LOG, mod, ISO 1000 | 0.57 | not measured | not measured |

The first column comes from other clips with the same settings than the last two. HEVC compression (106 to 129 Mbit/s) adds some of this smoothing, and its share was not measured. An attempt to express the noise reduction as a percentage failed, because the LOG curve could not be fitted well enough.

**Not tested:** 35 and 85 mm, other frame rates and stabilisation.

### Coverage of open gate, 2026-12-25, 20:39

- **Conditions:** share of a 4:3 Pro photo that each video covers, measured with `scripts/fov.py`.

| Video | 14 mm | 35 mm | 85 mm |
|---|---|---|---|
| Pro video with the mod, LOG off | 100.5 x 100.9 % | 99.2 x 99.6 % | 99.7 x 99.7 % |
| Pro video with the mod, LOG on | 100.4 x 100.8 % | 99.5 x 99.9 % | not measured |
| Pro video on stock, LOG off | 100.0 x 75.0 % | 99.9 x 74.9 % | 98.8 x 73.8 % |
| Video, Frame "Wide" with the mod | 60.3 x 60.5 % | 59.0 x 59.3 % | not measured |
| Video, 16:9 | 70.5 x 52.8 % | not measured | not measured |

### Other modes, 2026-12-25, 20:12 to 20:43

- **Build:** called the final build at the time, before the LOG switches were added.

| Mode | Result |
|---|---|
| Pro video 8K30 on 14 mm, 4K120 on 14, 35 and 85 mm, 1080p240 on 35 mm | Stock sensor modes, right size and rate, no gaps |
| Pro photo, 5 s exposure, 35 mm, RAW | Saved, 14-bit, exposure time and ISO right in the DNG |
| Photo 35 mm, Landscape & Night, Portrait | Stock sensor modes, photo saved |
| Front camera, Photo | Works, photo saved |
| Video 16:9 at 4K60, 14 mm | Stock sensor mode, 60.03 fps, no gaps |

**Not tested:** the telephoto extender, it needs the accessory lens.

### Pro photo, 2026-12-25, 19:49 to 20:12

- **Crash records:** no crash in any of these.

| Setting | 14 mm | 35 mm | 85 mm |
|---|---|---|---|
| RAW, default resolution | mode 31, DNG uses all 14-bit codes | mode 25, all 14-bit codes | mode 39, even codes only |
| JPG only | mode 31 | mode 25 | mode 39 |
| High Resolution (replaced on 2026-12-26) | mode 1, 50 MP JPG and 50 MP 10-bit DNG | same as 14 mm | mode 39, 50 MP JPG and 12.5 MP 14-bit DNG |

DNG black level 1024 and white level 16368 in the 14-bit files, 64 and 1023 in the 50 MP files.

### Pro video look, LOG off, 2026-12-25, 19:35 to 20:25

**4K30, 19:35 to 19:46,** same scene, auto exposure. Mean linear brightness (R G B, % of full scale) of the same part of the frame. An object in the foreground was moved between the stock and the final clips, so small differences are expected.

| Lens | Stock | Mod before the tuning patch | Mod now |
|---|---|---|---|
| 14 mm | 22.8 23.2 23.8 | 37.1 37.5 37.6 | 23.5 25.3 27.2 |
| 35 mm | 23.8 24.9 26.9 | 32.6 34.8 38.1 | 25.0 28.1 31.9 |
| 85 mm | 19.2 19.6 23.9 | 30.5 32.8 41.5 | 19.2 19.2 24.9 |

**With the tuning patch,** LOG off, photo taken while recording:

| Clip | Result |
|---|---|
| 4K30, 14, 35, 85 mm | 4080x3072, 30.00 fps, no gaps (no photo taken) |
| 4K60, 14 and 35 mm | 4080x3072, 60.04 fps, no gaps, photo saved |
| 4K60, 85 mm | 4080x3072, 58.25 fps, one 34 ms gap, photo saved |
| 1080p60, 35 mm | 1920x1440, 59.49 fps, one or two dropped frames, photo saved |

**60 fps, 19:47 to 19:59,** same measure. Objects in the scene were moved between the two sets, so only the look of the same objects can be compared closely. It matches.

| Lens | LOG off, stock | LOG off, mod | LOG on, stock | LOG on, mod |
|---|---|---|---|---|
| 14 mm | 23.8 24.2 25.3 | 23.9 24.5 25.0 | 13.9 13.9 13.8 | 13.6 13.6 13.3 |
| 35 mm | 26.8 28.8 31.4 | 25.2 28.1 31.7 | 14.7 15.3 15.4 | 14.3 15.1 15.3 |
| 85 mm | 23.6 22.2 26.0 | 19.2 19.2 24.8 | 14.6 14.8 15.7 | 13.4 13.7 14.9 |

**Other frame rates and LOG,** final brightness and tuning patches:

| Clip | Result |
|---|---|
| LOG off, 4K24 on 14 mm, 4K25 on 35 mm, 1080p30 on 35 mm | 24.00, 25.01 and 30.00 fps, no gaps. Photos while recording at 24 and 25 fps saved |
| LOG off, 4K50 on 85 mm | 49.73 fps, one dropped frame, photo saved |
| LOG on, 4K60 on 14, 35, 85 mm | 58.96, 59.77 and 58.52 fps, a few single dropped frames, HEVC Main 10, 4080x3072 |
| LOG on, 4K30 on 35 mm | 30.00 fps, no gaps |

The photo button is greyed out while LOG records, on stock too.

**Dropped frames,** 30 s clips on 35 mm at 4K60, 20:15 to 20:25:

| Clip | Frames | Dropped |
|---|---|---|
| LOG off | 1848 | 0 |
| LOG on | 1834 | 15 |
| LOG on, CPU and GPU clocks raised for the test | 1841 | 5 |
| LOG on, stock (3840x2160) | 1849 | 0 |
| LOG off and on at 1080p60 | 1850 each | 0 |

The image processor's firmware logs "DMI_STATUS polling timed out" during these clips. It is not the cause: LOG off logs it five times as often and drops nothing.

**Emulation** (`test_tune.py`): 6,901 scene and mode combinations, all pass.

### Brightness fix, 2026-12-25

- **Conditions:** lit scene, same manual settings, photos taken within three minutes. RAW is the mean green level as a share of full scale, JPG is mean linear green.

| Lens | Settings | RAW stock | RAW mod | JPG stock | JPG mod |
|---|---|---|---|---|---|
| 14 mm | ISO 250, 1/125 s | 8.20 % | 8.05 % | 21.2 % | 20.9 % |
| 35 mm | ISO 250, 1/125 s | 16.54 % | 17.05 % | 30.5 % | 31.2 % |
| 85 mm | ISO 160, 1/125 s | 1.51 % | 1.45 % | 1.76 % | 1.67 % |

- **Auto exposure,** lit scene, 14 and 35 mm: ISO 157 and 112 with the mod, 160 and 109 on stock, all at 1/100 s. (Taken before the gain limit fix.)
- **Almost dark scene,** 35 mm, ISO 12800, 1/10 s: auto exposure measures a frame luma of 15.4 with the mod and 15.8 on stock. Measured with the wrong black level and not repeated, see [Green tint in low light](#green-tint-in-low-light-2026-12-26-1803-to-1850).
- **Emulation** (`test_gain.py`): 1,215 cases per library, all pass. Modes other than the added copies give output identical to stock.

### Before the brightness fix, 2026-12-25

These cover readout mode, file format and stability. The newer tables above replace the Pro video and High Resolution results.

- **LOG off:** 4K60 on all lenses, 4K50 on 14/85 mm, 4K30 on 35/85, 4K25 on 35, 4K24 on 14, 1080p60 on all, 1080p30 on 14/85. Right mode and size, photos while recording saved, no crashes.
- **LOG on:** 4K60 on all lenses, 4K30 on 14/85, 4K25 on 35, 1080p60 on 35, 1080p30 on 14. HEVC Main 10, no dropped frames.
- **Pro photo:** 14-bit DNG on 14 and 35 mm, 13-bit effective on 85 mm. 0.6 s and 8 s exposures work. High Resolution also passed, but only because the scene was almost dark; it crashed later in a lit scene.

## History

Newest first. An entry describes the state at that time, the sections above describe the state now.

### 2027-01-02

- **10:42 to 10:50: clean state, files built again.** The user had used the phone at 10:39 and then asked to go on. The restart of the camera for the next test brought up the lock screen, so the tests stopped. Trial files taken off (31 installed files in place), 136 test files deleted (17,049 files remain in the camera folder, as before), camera settings put back (3 files), driver log off. All 17 files built again, identical to the tested set.
- **03:44 to 04:33: look of the front camera, more tests.** The new front mode used the default look. First fix, a number swap in `tune_patcher.py`, dropped because 14 mm also has a mode 7. Final: a copy in the front tuning file (ecbc48ae). Tried mode 1's lens shading and an own entry for LOG, both dropped. More clips on the front and on all rear lenses, photo comparison, see [the tests](#4032x3024-video-at-11-trial-2027-01-02-0224-to-0433). Open: missing frames in the first front LOG clip. The test for that was interrupted at 04:33 and recorded nothing.
- **03:29 to 03:42: crash fixed.** Cause: see [4032x3024 video at 1:1](#4032x3024-video-at-11). Scene 0x401 at 50 and 60 fps, `libvcf_configure.so` e64776dd. Photos while recording saved in 8 of 8 clips (4K60 on 14, 35 and 85 mm, 4K50, 4K25, 1080p30, 1080p60 on 14 and 85 mm), no frames missing, no new crash record.
- **03:00 to 03:27: own video modes, front, QSAT off.** Video at first still took the photo modes (the ratio rule has a tolerance of 49). The front camera did not start with its new mode (app quit at 03:08:37) and crashed the camera service once (`tombstone_08`, 03:15:25, "Frame Size Error Expected 3008 Actual 3024"), both because of its focus data; fixed. With QSAT off, LOG off at 60 fps is exact. **A photo while recording at 4K60 with LOG off then crashed the camera service** (`tombstone_09`, 03:27:19), caused by my QSAT change. The phone was at 44.7 °C, pause until 03:30.
- **02:05 to 02:54: 4032x3024 video, built and first trial.** Order of the user: all 4:3 video as 4032x3024, always 1:1, photo modes unchanged. First trial of the app about 02:17, tests from 02:24 to 02:54: LOG exact on all lenses at 30 fps, 14 and 35 mm at 60. LOG off at 60 fps was scaled by 1.001 on 14 mm and 1.016 on 85 mm.
- **01:42 to 02:03: 85 mm at real 60 fps, tested and installed.** 60.00 fps with LOG on and off, 50.00 fps at 50. Focus, brightness and noise as before. All clips and settings put back, 16 test recordings deleted, the shutter in Pro video is automatic again. No driver crash. Results in [the tests](#85-mm-at-60-fps-with-3024-rows-2027-01-02-0143-to-0201).
- **01:36 to 01:40: 85 mm at real 60 fps, built.** The user chose slightly fewer rows, with some room above 60 fps. `sensor_43.py` now reads 3024 rows in mode 12. Checked on the computer: the files for 14 and 35 mm come out the same as the installed ones, on 85 mm only modes 12 and 40 differ. The test on the phone did not start, because the phone was in use.
- **01:30 to 01:34: Normal 85 mm files back, phone cleaned up.** The last test file had stayed mounted since 2027-01-01, 23:21, by mistake. In that time six RAW photos and a clip were taken (23:24 to 23:31). The test file only changes modes 12 and 40, so photos are not affected. The clip has 16.656 ms per frame, which 85 mm cannot do, so it is from another lens. Deleted: the three test clips, the test mounts, the settings copy `prefs_fps` and temporary files. The shutter in Pro video was left at 1/125, because the camera was in use. A last test with fewer rows of focus data was prepared and not run, for the same reason.

### 2027-01-01

- **23:01 to 23:21: 85 mm at 60 fps in 4:3.** Three clips and 17 sensor timings measured. The shortest frame is 16.842 ms, 59.38 fps. The mod runs at 17.090 ms. Result in [85 mm at 60 fps in 4:3](#85-mm-at-60-fps-in-43). At 23:07 a failed copy emptied the 85 mm file in the mod's folder, it was put back within a minute and the camera did not use it. No new driver crash.
- **22:45 to 22:53: Zoom across lenses in LOG, question of the user.** Read the app, the sensor rules, the driver and old dumps. Result in [Zoom and lenses in Pro video](#zoom-and-lenses-in-pro-video-stock). Nothing changed, nothing tested on the phone.
- **21:50 to 22:45: Back camera flash always starts off (goal 25).** First built for the front camera by mistake of the request, corrected to the rear at 22:02. Another session worked on the layout at the same time and built and installed the app with both changes (898c541c, 22:22). Tested 22:26 to 22:39, all passed, results in [Back camera flash always starts off](#back-camera-flash-always-starts-off-2027-01-01-2226-to-2239). Found two older faults of the front camera after "Restore defaults", not fixed. The layout and the flash code were committed at 22:32 (a3a1705), this log entry is not committed.
  - Corrected: the saved value of the LOG switches under "The user's app settings".
- **21:35 to 22:28: Layout of the 4:3 modes (goals 23 and 24).**
  - Cause of the misplaced controls: the app places the controls of Pro video from the 16:9 picture, because stock Pro video is never 4:3.
  - First build be55fa45 (21:45, 97 hooks): kept the controls inside the 4:3 picture. Worked, but the user then asked for the opposite: picture up, controls off the picture. Replaced.
  - Build 990822e3 (21:56, 103 hooks): picture from y 228 to 1668 (before 312 to 1752), exposure settings at 1772 to 1889, zoom bar at 1728. Nothing moves or covers the picture when a recording starts. Left over: the value above each dial and the two sliders for colour temperature and tone still stood on the picture. The space between the picture and the shutter button is only 242 pixels high, so the next build moves the shutter button down.
  - Build 1be94646 (22:01, 104 hooks): shutter button 60 dp lower, all dials below the picture, sliders for colour temperature and tone smaller.
  - Build c1f5eeff (22:05, 114 hooks): round zoom dial below the picture, button "Filters" in the corner. Build 6073c635 (22:08): metering symbols higher.
  - Found in 8K: a tap in the middle of the picture switched to the front camera, an older fault of the front button. Fixed in 898c541c (22:22, 114 hooks), which stays on the phone. Results in [Layout of the 4:3 modes](#layout-of-the-43-modes-2027-01-01-2145-to-2224).
  - Test files deleted, app settings put back. Not committed.
  - All builds after be55fa45 also contain an untested flash setting by another Claude session, which worked at the same time. Up to 1be94646 it was for the front camera, from c1f5eeff on for the rear ones.
- **21:12 to 21:32: Front button turned the wrong way (goal 22).** Reported by the user. Cause found in the angle stored in `Front.java`, shown on the phone with a simulated tilt, and fixed. App c2c2ba6d installed at 21:28 (31 of 31 files mounted). Results in [Direction of the front button](#direction-of-the-front-button-2027-01-01-2117-to-2128). No photo or video was taken (17,042 files in the camera folder before and after), app settings put back from `prefs_0101b`. The first time (21:28) this had no effect, the app still opened on the front in Pro video: probably an app process was still running and wrote its old values. Done again at 21:30 with the app stopped and checked value by value: only the time of the last start differs. Not committed.
- **21:08: This log reorganised.** At the user's request, for clearer and more consistent information. Nothing on the phone or in the code changed.
  - New: "How to read this log", "Tried and not used", "App builds", a table of functions. Open work is split into to do, not tested, later and done. Features, tests and history entries now all have the same form and order.
  - Corrected: two files of the page "Audio" were missing in the list of replaced files. The comparison of Rawr files at 50 MP stood under "Flash with RAW".
  - In `AGENTS.md` the rule for "Last updated" and "State" is clearer: only the latest changes, never added to.
- **20:38 to 20:57: Front RAW photos black in Lightroom (goal 21).** Reported by the user. Cause found in the header field BaselineExposure, fixed in `Pro.java`, app e043472d installed at 20:54 (31 of 31 files mounted). Results in [Black front photos](#black-front-photos-2027-01-01-2038-to-2057).
  - The user's 6 broken photos were corrected in place on the phone (one byte each, dates kept, checked against the PC copies by SHA-256); the originals are in `bitdepth/black/orig`.
  - New tools `scripts/dngfix.py` and `scripts/dnglev.py`.
  - 13 test photos deleted (17,042 files in the camera folder, as before), camera settings put back from `/data/adb/x200u-camera-mod/debug/prefs_0101`, the older copy `prefs_0420` deleted. Committed at 21:02 (515ebc6).

### 2026-12-27

- **05:14: This log checked.** At the user's question. It was not fully up to date. Corrected: "What works" and "Limits" had nothing about the Audio page, the position of the red border switch was old, two history entries stood above the first line of this section, the time at the top was ahead of the clock, and some audio results were worded more surely than measured.
  - On the phone only read: 31 of 31 files mounted, app 2d8dcba0. Nothing committed since 81526e9.
- **04:43 to 05:13: Page "Audio" (goal 20).** Built, installed and tested, all numbers in [Audio page, 2026-12-27](#audio-page-2026-12-27-0443-to-0512).
  - Builds on the way: c416a895, dfc0bb9d (header like the app's pages), one with the right switch colours, 93ec3366 (real filter shapes), 2d8dcba0 (writes the sound file again at each app start, installed 05:05).
  - New part `audio` in `mount.sh`, 31 files.
  - All test clips deleted (17,543 files in the camera folder as before), camera settings put back from the copy of 04:34, that copy and my temporary files deleted.
- **04:32: This log checked.** The whole log, at the user's question. Nothing changed on the phone. It was not up to date.
  - Corrected: "What works" had no front camera, no Flash mode, no one-tap flash and none of the switches; the file list still said that two files were not installed; the front camera section still said "In progress", its table was broken and some hooks were missing; `test_copy.py` no longer runs; the app settings at the end were from 2026-12-26.
- **04:30 to 04:43: How the sound file is read.** Found out how the sound file is read and what its numbers mean, with test clips in Pro video. Playing a test signal into the recording software did not work, so room noise was used.
  - A patched `libvivoozo_new.so` that forces a new start of the software was mounted for a short time, then dropped because a change of the recording mode does the same. `audioserver` was restarted for this. Stock library back since then (7f47bee7).
- **04:20 to 04:28: Audio level in video on stock.** Looked up how the audio level works in video (question from the user): fixed gain, compressor and limiter, no automatic gain. Only read, nothing changed on the phone. See [Audio level in video](#audio-level-in-video-stock).
- **04:16 to 04:30: Flash mode with a light top bar (goal 19).** The white now covers the top bar too and starts 8 pixels below the status bar, and the area around the picture is grey 216 instead of white 255.
  - Two faults of the first builds fixed (light strip over the lens and a dark menu while a menu was open). App 1e7ac3b3 installed, results in [Flash mode with a light top bar](#flash-mode-with-a-light-top-bar-2026-12-27-0420-to-0427).
  - The user had taken 5 photos and 2 videos between 04:12 and 04:14 and turned one-tap flash on; those stay.
  - My 2 test files deleted (17,543 files as before), settings put back from `/data/adb/x200u-camera-mod/debug/prefs_0420`, the older copy `prefs_0317` deleted, `stay_on_while_plugged_in` back to 0. Committed at 04:30 (81526e9).
- **03:46 to 04:12: Front camera, rest of the tests.** All numbers in [Front camera, 2026-12-27](#front-camera-2026-12-27-0330-to-0412). Two more faults fixed: Flash mode lost full brightness after leaving the app and coming back (app 74846501), and the lens bar of the front camera sat 22 pixels lower than the rear one (app 8ce64113, installed 04:03).
  - Corrected here: turning the flash on with a manual ISO sets ISO to automatic, on stock too; the log said that the flash stays off.
  - Cleaned up: 23 test files deleted (17,536 files in the camera folder, as before), camera settings restored from `prefs_0317`, driver logs and temporary files deleted, logging off, stay-awake back to 0.
  - The screen timeout was changed from 60 s to "never" by MacroDroid during the tests, not by the mod or the tests; left as it is.
- **03:37 to 03:46: Front camera, one-tap flash, flash off, LOG recording.** **One-tap flash works** on the rear in photo mode: setting off = vivo's menu (Auto, Turn on, Always on, Off); on = one tap switches Always on and Off (driver: flash mode TORCH, state FIRED). On the front one tap switches the white screen.
  - **Flash off after a switch** also right on the rear: photo to video and back, rear to front, front to rear (6 of 6 switches so far). EV is separate (front 0, rear -0.7).
  - Front RAW photo with the white screen on: DNG 4080x3072, black 64, white 1023, saved, no crash.
  - **Front LOG recording works**, open gate 30 fps: HEVC Main 10, 4080x3072, 124 frames, longest gap 33.4 ms, full range, bt709 tags as in the rear LOG clips, all four values of the two lowest bits equally often (25 % each, so real 10 bits), LUT not in the file, red border shown.
  - Fault found: "Failed to open camera" showed for about 2 s after each front clip (also in the old test at 23:49, not noticed then) and after rear to front. Harmless, but wrong. Cause, from the app's own log (`/data/bbklog/camap_log`): `CameraTypeZoomManager.getRealSupportCameraType` has no list for the front camera in Pro, so the app refuses every zoom value (`not this cameraType key = pref_zoom_value`). Fix: `Front.lenses()` returns "Master". Installed 03:44 (app b363203a), message gone after a clip.
- **03:31 to 03:37: Front camera, Flash mode, crash after LOG fixed.** First tests of the new functions. **Flash mode on the front works** in Pro video and Pro photo: white from below the top bar, top bar dark, controls dark and visible, window brightness 1.0.
  - The white screen lights the scene (video ISO 5977 to 3979, photo 12800 to 10130 at the same shutter speed).
  - **Switching from front LOG video to photo crashed the camera service** (`tombstone_04`), a fault of my front LOG changes; cause found and fixed in `com.qti.chi.override.so` (0c59a818 to 91bedd96, 28 bytes differ), installed 03:34, 30 of 30 files mounted. After that 4 of 4 switches are fine, the flash is off after each one, and the app stays on the front camera. A cold start in front Pro photo works too.
- **03:30: Front camera, start without a crash.** The user unlocked the phone and opened the camera: it starts on the front in Pro video with LOG on, without a crash. Stay-awake while charging turned on for the tests (`stay_on_while_plugged_in` was 0, set back afterwards).
- **03:16 to 03:28: Front camera installed, crash at start fixed.** The user unlocked the phone. Camera settings saved to `/data/adb/x200u-camera-mod/debug/prefs_0317`, then all 30 files installed (30 of 30 mounted).
  - The app crashed at start, 4 of 4 times, with the front camera in Pro video and LOG as the last mode. The camera could not be opened from 03:17 on. The phone locked itself (screen timeout 60 s) before the cause was found.
  - Fixed and installed at 03:26 (app e07a265d, 79 hooks; 30 of 30 files mounted), not run yet. A build with extra log lines (1459b3bd) was on the phone for about 5 minutes in between. No new crash record from the driver (still 32, tombstone_03).
- **03:07 to 03:14: Flash off after a switch (goal 17), one-tap flash (goal 18).** Built, not installed (phone still locked and asleep at 03:10): flash off after every switch (goal 17) and one-tap flash (goal 18). The front camera's Flash mode is no longer remembered.
  - Also fixed before its first use: full brightness for Flash mode now belongs to the open window, so it works again if Android closes and reopens the camera's window.
  - App 3bbe359a, 78 hooks.
  - Test on the PC with the compiled code and stand-ins for the app's settings: 29 of 29 checks passed (all switches between photo, video, front and rear; no reset at app start or lens change; one tap from each of the four values; not in video or on the front; "Restore defaults"). This does not show how the real app behaves.
- **02:52 to 03:05: Front camera: LOG curve, open gate, default quality, Flash mode.** Built, not installed (phone locked since about 02:50): LOG curve at 1/4 for the front (`loglut_patcher.py`), less exposure in LOG on the front, open gate, own default video quality, Flash mode, staying on the front when switching modes. App 6bca57b4, 76 hooks.
  - `test_loglut.py` runs the table loop in an emulator: without the switch the table is vivo's to the bit, with it every value comes from a quarter of the RAW value (RAW 0, 1024, 16383 give 95, 373, 690 instead of 95, 529, 853).
  - `app/build.sh` does its independent steps at the same time now: 57 s, same file as before.
- **02:45 to 02:52: Default video quality for the front (goal 16).** The user asked for a separate setting for the front camera under "Default video quality" (goal 16) and agreed to open gate at 30 fps on the front. The user was using the phone at 02:45 and it is locked since, so nothing on it was changed.
  - Read the library that applies the LOG curve (`liblog_lut.so`): it copies the 16384 entries of `Log_LUT.txt` into a table for the graphics chip, one entry per RAW value.
- **00:17 to 00:35: Front LOG: colours and brightness looked at.** Front in automatic exposure (ISO 9413, 1/25 s, dim room): flat picture with LUT off, normal looking with LUT on, colours plausible, noise visible (noise reduction is off by the user's own LOG switches). Judged by eye only.
  - 35 mm after all driver changes, 4K60, automatic exposure: LOG with LUT on, LOG with LUT off and LOG off all give a picture (ISO 12800, 1/62 and 1/100 s). Rear photos, 14 and 85 mm and recording were not checked.
  - **Found: LOG on the front has too little room for highlights.** On the rear, vivo's exposure control in LOG gives the 14-bit mode 16 times less gain (`com.vivo.stats.aec.so`, `CArbitrator::ArbitrateDCGExposure`), so normal white sits at 1/16 of the RAW range and 4 stops are left above it. On the front this does not happen, normal white sits at the end of the range.
  - Plan: take 2 stops less gain on the front sensor (costs 0.3 to 0.7 stops of noise at ISO 800, nearly nothing from ISO 1600, by the noise measured on 2026-12-26) and read the LOG curve at 1/4 of the RAW value for the front. Then normal brightness matches the rear and 2 stops of highlights are left.
- **00:10 to 00:17: Front LOG: black level fixed.** New tool `driver/fronttune_patcher.py` adds a LOG set to a copy of the front tuning file for sensor modes 1 to 4 (no existing entry changes), and `frontlog_patcher.py` makes the driver choose it: feature 1 = 2 in `com.qti.feature2.rtpostproc.sm8750.so` (new target), feature 2 = 118 or 172 in `com.qti.feature2.gs.sm8750.so`. vivo's code does both only in the mode with two exposures, which the front does not have.
  - The driver log shows `feature 2 118 scene 78` for the front.
  - Black, ISO 800, 1/8000 s: 180 before, 106 with the first version of the set, 10 with the second. The rest in between came from the black level entry: the front's is written as 480 + 544, and the first step of the LOG pipeline subtracts only the 544.
  - Mounted files: 28. No new crash (still 32 crash records, the last is `tombstone_03`).
  - The values 10 and 180 of 00:02 were measured with LUT on (35 mm) and LUT off (front), so they were not strictly comparable; LUT is the setting that shows a normal-looking preview.
- **00:02 to 00:10: Front LOG too bright: cause found.** Dark picture (ISO 800, 1/8000 s, LOG on): 35 mm shows 10/255, the front 180/255.
  - Giving the front the same 14-bit RAW format as the rear (`frontlog_patcher.py rtmcx`) changed nothing: still 180. So the RAW path is not the cause.
  - `/vendor/camera3rd/vivo/logLut/Log_LUT.txt` has 16384 entries, takes 14-bit input with the black level already subtracted (0 gives 95, 64 gives 237, 1024 gives 529, 16383 gives 853) and gives 10-bit output; an earlier note that it expects black at 1024 was wrong.
  - The cause is the image tuning. The rear tuning file has a set for LOG (use case 2, features 2 and 172), and its set for that sensor mode switches off local and global tone mapping, the first gamma, the 2D colour table and the tone curve tool. `com.qti.tuned.pd2454_s5kjn1.bin` (front) has no LOG set, so the front puts its normal gamma and tone mapping on top of the LOG curve.
  - Next: add a LOG set to a copy of the front tuning file and make the driver choose it.

### 2026-12-26

- **23:48 to 2026-12-27, 00:05: Front LOG: first picture.** Front camera in Pro video.
  - Without LOG it opens at once and a 4K30 clip is fine (23:49:23: HEVC 8-bit 3840x2160, 92 frames in 3.07 s, longest gap 33 ms).
  - Switching LOG on crashed the camera service (23:49:33, `tombstone_03`, from my test). Cause: vivo's LOG pipeline takes the RAW frame of the sensor over a link that the driver only builds for cameras in a DCG mode, and from a port that only exists with two exposures. The front camera has neither, so the pipeline had no input.
  - New patch [frontlog_patcher.py](driver/frontlog_patcher.py) in `com.qti.chi.override.so` and `com.qti.feature2.gs.sm8750.so`, both parts only for camera 1 in LOG.
  - First try 23:55: no crash, but no picture either (link starts at the missing port); app closed itself. Second try 23:59: pipeline complete, but the link was dropped again for every picture. Third try 00:00:18: live LOG preview from the front camera, no crash. The picture is far too bright and flat: dark parts at about 65 % grey-green.
  - Switching from Pro photo to Pro video while on the front goes back to the rear camera (to fix).
- **23:25 to 23:50: Front High Resolution and 12-bit RAW.** Measured that a summed 50 MP shot beats the 12.5 MP mode at low ISO and loses at high ISO. Changed `PD2454.json`, `libvivo.vas.adapter.vcf.so`, `libvcf_features.so` and the app (aa3123b2). Four failed tries on the way, see [Test results](#test-results).
- **23:16 to 23:25: Front Pro photo works in all three formats.** Fixed the empty DNG (`driver/front/copy.c`, new file `libvcf_features.so` in the mount list, 26 files) and the stuck automatic exposure (hook in `b2.D`). Tests in [Test results](#test-results).
- **23:04 to 23:16: Front camera: first picture.** Installed the front camera version. The button shows left of 0.6 and switches to the front camera.
  - First try: no frames, "open camera time out". Second try with vivo's front stream map: camera service crashed once (`tombstone_02`), wrong sensor mode. Third try with front rules in `PD2454.json`: live picture 0.6 s after the tap, no crash.
  - Compared with vivo's own front photo mode, opened through a photo request from outside (`am start -a android.media.action.IMAGE_CAPTURE`).
  - A new start of the camera opens on the rear camera.
- **21:50 to 23:06: Front camera started (goal 14).** Asked for by the user. Read how the app decides which modes a camera has, how it stores settings and how it draws the zoom bar, and read the front sensor's modes from the driver files. Wrote the first version of `Front.java`. App settings backed up at 23:03. Nothing on the phone has changed yet.
- **20:18 to 20:20: Cleaned up.** Deleted the 18 test files (15 clips, 3 photos, two of them by mistake in Pro photo) from the phone, the camera folder then matched the list from 20:05. App settings put back from the backup of 20:05, app logging off, temporary files removed.
- **20:02 to 20:18: Red border while recording (goal 13).** Asked for by the user, with a setting.
  - Found the class that draws the grid lines (`CameraPreviewCover`, `coverui/f` in classes3): it hears every recording state in every mode. Wrote `Border.java` and the switch.
  - App settings backed up again at 20:05, because the user has since changed the photo format to RAW.
  - First build (462cea67, 20:07): no border, the grid lines sit in a `RelativeLayout`, not a `FrameLayout` as assumed. Second build (8a76147e, 20:10): border shows during a 4K60 LOG clip, 9 pixels wide, exactly on the edges of the picture, and is not in the video file.
  - Tested pause, lens change, leaving the app, 1080p, the normal video mode, the switch and dropped frames, all fine.
- **19:47 to 19:52: Cleaned up.** Deleted the 85 test files (84 photos, 1 clip) from the phone, the camera folder then matched the list from 19:07. App settings put back from the backup of 19:04 (RAW+JPG, as before), app logging off, temporary files removed.
- **19:30 to 19:46: Format RAW, more tests and final build.** Tested RAW with 1 s and 4 s, bracketing, interval shooting, flash and "Restore defaults", all fine. Added: a RAW photo without a DNG request keeps its JPG. Checked with a test build that forces this (4 of 4). Final build mounted at 19:42, main tests repeated.
- **19:20 to 19:30: Format RAW, gallery button and icon.** Second to fourth build. The gallery button opens the DNG (its "only for the lock screen's list" mark is cleared, and the photo counts as pending until the DNG is saved), also after an app start. RAW+JPG icon enlarged.
- **19:00 to 19:20: Formats RAW+JPG and RAW (goal 12).** The user asked to rename RAW to RAW+JPG and to add a RAW format that saves only the DNG (goal 12).
  - Read how the app builds the menu and saves a photo. Baseline shot at 19:07 with the installed version: one DNG and one JPG. Wrote `Raw.java` and the hooks, first build at 19:13, mounted at 19:14.
  - It wrote the right files (RAW 3 of 3 photos only DNG, plus a series of 4; RAW+JPG 2 of 2 both; JPG 1 of 1), but the gallery button still opened the last JPG: the DNG request has no capture id, so it was never matched to its photo. Now matched by time stamp.
  - The first test script wrongly put 7 of the user's hidden files (`.cache`, six unfinished Rawr videos) on the list of test files to delete. Taken off again at 19:17, nothing had been deleted.
- **18:20: Bit depth of 85 mm in this log.** The user asked why the log does not name a different bit depth for 85 mm in High Resolution. It is the same as on the other lenses now. Added a table per lens under "What works".
- **18:07: Tools folder moved.** Moved from `../rawr-app/.rawr-tools` to `../rawr-x200u/.rawr-tools` (not by this session). Path changed in 19 scripts, `adb` and Python work.
- **18:00 to 18:48: Green tint in low light fixed.** The user reported a strong green tint in low light in 14-bit Pro photo, for example at 1/1000 s, and asked to use High Resolution as the reference.
  - Found the cause (black level of the default tuning, too high for the 14-bit modes), confirmed it with test files, chose the values against High Resolution, and added the two tuning files to the mod: 25 files.
  - First installed at 18:33, blue on 14 mm changed and installed again at 18:44 (65029c07dd85c9f8 for 14 mm, d40d983b804b2712 for 35 mm). No new crash record.
  - Found on the way: Pro video with LOG off on 35 mm is green in low light, still open. At 18:42 the user had Messages open during a test, no taps went there.
  - Afterwards 25 test files, the driver logs, the `debug` folder and temporary files were deleted from the phone and logging turned off. Camera folder as before (17,488 files), app settings the same as before except time stamps.
  - This log was only updated from 18:36 on, not during the first half of the work.
- **18:00 to 18:15: Project folder moved, git repository made.** Moved this folder from `rawr-app/` to `vscode Projects/x200u-camera-mod` at the user's request. The tool paths in 19 files were changed to `../rawr-app/.rawr-tools`.
  - Checked from there: phone reachable, 23 files mounted, helpers load, `vas_patcher.py` gives the same file, `app/build.sh` gives the same app (d4eda5b0).
  - Local git repository made and linked to GitHub, nothing committed or uploaded yet. Nothing changed on the phone.
- **18:00: More than 10 bits on 14 and 35 mm.** Checked all modes of the 14 and 35 mm sensors for a single shot with more than 10 bits at 50 MP: there is none. Nothing changed on the phone.
- **17:43 to 17:55: Renamed version tested.** Mounted and tested: single 50 MP shots on all three lenses, everything else as before. 21 test files deleted, 17,482 files in the camera folder as before. `AGENTS.md` is now in this folder (moved at 17:44, not by the assistant), link corrected.
- **17:36 to 17:45: Renamed to x200u-camera-mod (goal 11).** Everything, at the user's request (until then cam-stock-mod).
  - Renamed: the project folder, the folder on the phone (`/data/adb/`), the app package (`x200ucameramod`, hyphens are not allowed there), the APK, the system properties, the log tag, the file with the user's switch settings (moved, content unchanged). Older entries here use the new name too.
  - App and four driver files rebuilt, because the property names are inside them.
  - The first try to rename the folder failed, my own shell was still in it.
- **17:35 to 17:50: More than 10 bits on 85 mm.** The user insisted that 85 mm has a high resolution way to more than 10 bits, and was right: the 200 MP readout, summed. Measured with the test program, nothing in the mod changed, test files removed.
- **17:30 to 17:39: Shot merge removed (goal 8).** At the user's request. Taken out of `Iq.java` and `Pro.java`. `camera.qcom.so`, `libvcf_session.so` and `libvcf_features.so` are stock again (checked by checksum) and no longer in `targets.txt`: 23 files. `libvivo.vas.adapter.vcf.so` is made by `vas_patcher.py` again. Mounted at 17:39 (app e71ea297), not tested in that form because the rename came right after.
- **17:30: 85 mm in earlier versions of the mod.** The user meant an earlier version of the mod, and was right: from 2026-12-25, 20:11 to 2026-12-26 about 05:04 the rule that keeps vivo's 50 MP mode in High Resolution covered only 14 and 35 mm. 85 mm used the mod's 14-bit mode (39): one shot, 4080x3072 DNG, 13 bits in effect. In the version of 04:47 the JPG with it was enlarged to 8160x6144. No sample of an 85 mm High Resolution photo from that evening was kept, this follows from the rule and the photo of 04:47. The same DNG is what default resolution gives now.
- **17:20: Bits on 85 mm before the mod.** The user asked whether 85 mm had more bits at 50 MP before the mod. Checked 1,150 old DNGs (read only): no, 10 bits on all lenses.
- **16:43 to 17:10: Dark flash fixed, only Pro mode (goal 10).** The user unlocked the phone and reported a black flash when switching lenses.
  - Found and fixed in `aec.c`. Then all modes except Pro switched off and the mode bar hidden. App sha ad4e74b6, `camera.qcom.so` 0516680000fc4f6f.
  - 25 test files deleted, logging off, 17,482 files in the camera folder as at the start.
  - The user asked not to look at Rawr files for this work.
- **09:30 to 10:00: 14-bit 50 MP by merging two shots, finished (goal 8).** DNGs on all three lenses, switched on by the app, now part of the mod (26 files).
  - Added the alignment (09:44). Fixed `raw50` staying on after leaving Pro photo.
  - Tested, then test photos (110 files), test properties and logging removed from the phone. The camera folder has its 17,478 files, the app settings are the same as before except two time stamps. The phone was locked by a test (screen off), the later tests ran from the lock screen camera.
- **09:30: Merge works on all lenses.** With two frames, on 14, 35 and 85 mm with the flag set by hand. Clipped highlights now end at the white level. App version of 09:24 crashed at every start (own mistake in a hook), corrected. Three libraries added to `targets.txt` (26 files), not yet deployed.
- **09:02 to 09:20: First merged DNG.** 14-bit 50 MP, on 14 mm (09:12). Exposure of the second picture is now set in the sensor code, and lands one picture earlier than its request. Four test libraries mounted.
- **06:12 to 06:35: Two frames per photo.** Found the places in vivo's photo path where a second frame can be planned, exposed and merged. Test version of the photo planning library mounted at 06:16, two 50 MP frames per photo, no crash. Changing the exposure in the frame plan or in auto exposure had no effect.
- **06:12: Two frames at two gains measured.** More than 10 bits at 50 MP: found that the sensor merges its gains only at 12.5 MP.
  - Put the normal sensor files and gain libraries back at 06:05 (checked by checksum), modes 11, 13, 18 and 31 gave frames afterwards.
  - Measured two 50 MP frames at two gains: 2.3 to 2.65 stops cleaner shadows.
  - Deleted the test frames from the phone; `mount.sh status` shows 23 patched, Pro photo opens in mode 31.
- **05:12 to 05:53: Register tests on 14 mm.** Tests for more than 10 bits at 50 MP with a test program and changed sensor files on 14 mm. The sensor can read both gains at 50 MP and the phone can receive a 14-bit 50 MP stream. Merging inside the sensor does not work yet. The camera driver crashed many times during these tests (`tombstone_31` and all newer ones, the old records were overwritten). It restarted by itself each time.
- **05:11: 50 MP with as many bits as possible.** The user wants the 50 MP DNG with as many bits as possible, 14 bits on the main lenses. Work on that started.
- **05:04 to 05:10: 50 MP DNG at every ISO.** On all three lenses, mounted (23 files) and tested, also with the flash. No crash. App settings compared with the backup: same. 104 test files deleted from the phone, 17,478 files left in the camera folder, as before.
- **04:58 to 05:03: 14-bit High Resolution given up.** The user wants the highest resolution DNG in High Resolution, not a 12.5 MP one, so the 14-bit version from 04:47 is given up.
  - Checked stock with the mod unmounted: RAW with High Resolution at ISO 250 saves a real 50 MP 10-bit DNG on 85 mm too (8160x6144, sensor mode 18).
  - Earlier versions of this log said that stock has only 12.5 MP there, which was wrong: that photo was taken with the mod's 14-bit mode or in dim light.
  - SuperRAW with High Resolution saves 12.5 MP on all lenses, dim or at ISO 250. All sensor modes at 50 MP are 10-bit, on 85 mm too.
  - New version being built: 50 MP DNG at every ISO on all lenses.
- **04:54 to 04:58: Flash with RAW tested (goal 9).** It works. Fired on 14, 35 and 85 mm in High Resolution and on 35 mm at default resolution. No crash.
- **04:51 to 04:54: Flash with RAW started (goal 9).** The user asked for the flash with RAW, and for RAW directly from the sensor on all lenses in High Resolution. Checked the DNGs: unprocessed sensor data. Found the app rules that make RAW and flash exclude each other, build started.
- **04:45 to 04:51: 14-bit High Resolution works.** The app sends no `advance_fullsize`, and a missing DNG type counts as 12.5 MP. Mounted at 04:47 (22 files), tested on all three lenses, no crash.
- **04:39 to 04:45: 14-bit High Resolution, two failed versions.**
  1. App sends `advance_fullsize=0`: 14 and 35 mm stayed in a 14-bit mode at ISO 250, no crash, JPG 8192x6144 with the right picture. The DNG was unusable: marked 8192x6144 and all zeros, because the app kept the empty 50 MP buffer instead of the 12.5 MP one.
  2. App unchanged, one instruction patched in `libvivo.vas.adapter.vcf.so` (always vivo's branch for more than ISO 500) and no High Resolution rule in `PD2454.json`: the camera service crashed twice when the camera opened (`tombstone_29`, `tombstone_30`, `RoiBoundaryCheck` in `com.vivo.stats.af.interface_2.0.so`). It is the crash from 2026-12-25 about 20:00: with `advance_fullsize=1` vivo's autofocus gets a frame size of zero in a 14-bit mode. The library patch was removed again.
- **04:25 to 04:39: How stock chooses in High Resolution.** The user wants 14-bit High Resolution in the stock app. Found how stock chooses: 50 MP frames up to ISO 500, 12.5 MP frames above it or at slow shutter speeds, JPG 50 MP in both cases. Reference photos taken with the version from 04:22. In the app RAW and the light exclude each other, so choosing the light silently changes RAW to JPG.
- **04:22 to 04:25: 14-bit for High Resolution looked into.** On 14 and 35 mm. Vivo's sensor data and Rawr's own files show 10-bit only at 50 MP. Nothing changed. The three test clips were deleted from the phone.
- **04:11 to 04:22: Separate stabilisation switches (goal 7).** Separate switches for optical and digital stabilisation built, mounted and tested (22 files). Rawr opened for 42 s to look for the crash again, no crash. Driver logging was on for about a minute. App settings compared with the backup: same.
- **04:06 to 04:11: Driver crash with Rawr open.** Started on the switch for optical stabilisation. Found a driver crash record from 04:03:11 that the check before it had missed: the camera driver crashed while Rawr was open.
- **04:00 to 04:05: Stabilisation on stock.** Checked at the user's question whether Video stabilization off also turns optical stabilisation off. It does. Rawr keeps optical on. The setting was switched on for about a minute and then off again. Nothing recorded, nothing in the mod changed.

### 2026-12-25

- **22:15 to 22:18: Cleaned up.** All switches back on, stabilisation and torch off again, app settings compared with the backup (same). 45 test files, driver logs and temporary files deleted from the phone, logging off, start test passed. Two clips and a picture of the settings page kept in `bitdepth/samples`.
- **22:09 to 22:14: LOG switches, other modes.** Other modes checked with all switches off: LOG off, Video and photos are not affected.
- **22:03 to 22:09: LOG switches in the app (goal 6).** The settings work in the app, on all three lenses. 22 files mounted. The first version could not switch a step back on without reopening the camera, the second one starts a new session when the settings page closes.
- **21:50 to 22:00: LOG switches, distortion correction.** Patched `libeis_process.so` loaded, distortion correction switches off as intended. App switches written, build started. The three driver files added to `targets.txt` and `driver/stage`.
- **21:36 to 21:50: LOG switches, clips compared.** Compared clips for each switch, lit and dark. Found that vivo's stabiliser does the distortion correction, not the app setting "Ultra wide-angle correction". Setting `vivoEISetLDCOpen` in `com.vivo.algo.eis.so` had no effect, the flag in the lens table of `libeis_process.so` works.
- **21:16 to 21:36: LOG switches, driver part.** Built the driver part of the LOG switches. A first patch of `camera.qcom.sm8750.so` had no effect, the stages run in `libcamxhwlipedriver.so`. With that file patched, the driver log shows each of the six steps off when its digit is set (4K60, 14 mm). No crash. Eight recordings started for checking the picture.
- **21:00 to 21:15: Which processing Pro video applies.** Checked at the user's request which noise reduction and other processing Pro video applies. LOG has spatial and temporal noise reduction and sharpening on, the same on stock. The mod was off for about a minute for the stock clip, then all 19 files were mounted again. Test files and driver logs removed from the phone, driver logging off, app settings unchanged. One LOG clip and one RAW photo kept in `bitdepth/samples`.
- **20:55: Final check.** Emulator tests pass and all 19 mounted files match this folder.
- **20:46: Cleaned up.** Deleted 107 test files, the driver logs and temporary files from the phone, and 14 GB of test media here. Samples are kept in `bitdepth/samples`. App settings restored.
- **20:39: Field of view.** Measured: Pro video covers the full sensor, Video "Wide" about 60 %. Earlier versions of this log called "Wide" open gate, which was wrong.
- **20:27 to 20:38: Full height in Video "Wide".** Tried to make Video "Wide" read all rows. It crashed the camera service three times and was removed.
- **20:18 to 20:25: Dropped frames in LOG at 4K60.** Found that LOG at 4K60 drops about one frame every two seconds, and that stock LOG does not.
- **20:15: Pro video look at other frame rates.** The 60 fps look matches stock, LOG off and on. 24, 25, 30 and 50 fps pass.
- **20:11: High Resolution crash fixed.** On 14 and 35 mm the selection rule keeps the stock mode. No crash on any lens. The autofocus patch from 20:00 was removed again.
- **about 20:00: High Resolution crash.** High Resolution photos on 14 and 35 mm crashed the camera service several times while testing. First cause: vivo's autofocus code divides by a frame size of zero. A patch for that only moved the failure into the photo engine, because the 50 MP photo cannot be taken from a 14-bit mode.
- **19:58: Stock clips.** Recorded 4K60 reference clips on stock, LOG off and on.
- **19:48: Recheck.** LOG at 4K60 and 4K30 and Pro photos in RAW and JPG rechecked: no crashes.
- **19:46: Pro video look fixed.** Pro video now looks like stock. The tuning patch works in `com.qti.feature2.gs.sm8750.so`. Three earlier attempts in `chi.override`, `rtmcx`, `mcreprocrt`, `generic` and `libchifeature2` had no effect, because the driver does not call the copies in those files. They were removed again.
- **19:32: Work resumed.** The user had deleted all test photos and videos from the phone. LOG was on and 0.6x selected.
- **16:21: Pro video look, cause.** Found why Pro video with LOG off had more contrast than stock: the tuning files have no entry for the added modes.
- **16:16 to 16:19: Pro video tested.** Pro video at 4K60, 4K30 and 1080p60, LOG on and off, all lenses: right modes and sizes, no crashes.
- **16:15: Brightness tested.** Photos at identical manual settings match stock within 5 % on all three lenses.
- **16:10: Gain limits.** Gain limits of the added modes fixed, so manual ISO below 1144 (85 mm: 400) is obeyed. 85 mm sensor gain is no longer scaled, only capped at 16.
- **16:00: 85 mm gain, wrong attempt.** Tried a factor of 4 for 85 mm. Wrong: auto exposure hides the real gain on this lens, and the sensor had been at its cap. Only manual exposures are reliable for comparing gain.
- **15:58: Log started (goal 5).** Started this log and `AGENTS.md` at the user's request. The user moved the phone so that it sees a real scene.
- **15:51: Gain fix, second version.** Reported sensor gain divided by 16. Brightness now matches stock.
- **15:44: Gain fix, first version.** Mounted. RAW matched stock, but JPG and preview were about 16 times too bright because the driver feeds the result back in.
- **15:30 to 15:39: Pictures too dark.** Found that the 14-bit pictures were four stops too dark at the same settings. Earlier checks had missed it because auto exposure raised the gain.
- **15:20 to 15:29: LOG works again.** After `raw16_patcher.py` was made to check whether LOG is on.
- **about 15:13: LOG crash.** LOG crashed on every lens because the RAW16 patch also applied to LOG. While the camera was down, test taps went to another app that was open on the phone. All tap helpers now check first.
- **before 15:00: First 14-bit patches.** Added the 14-bit mode copies, selection rules, autofocus, RAW16, photo engine and video pipeline patches. Fixed the crashes found on the way.
- **about 03:00: 14-bit DCG ported.** Ported the 4:3 14-bit DCG patches from the RAWR guide to this build. Gave the mod its first name.
- **about 02:00: Open gate video.**

## App builds

Newest first, by the start of their SHA-256. Builds before 2026-12-26, 16:43 and builds 1 to 4 of the format RAW have no checksum in this log. Add a row for each new build that was on the phone.

| Build | Time | Hooks | What changed |
|---|---|---|---|
| **898c541c** | 2027-01-01, installed 22:22 | 114 | front button no longer over the whole height in 8K. Also contains the back camera flash setting (goal 25). **On the phone now** |
| 7be8dadb | 2027-01-01, 22:16 to 22:18 | 116 | test build, 6073c635 with a simulated tilt. Before it 0ffda604, whose tilt had no effect |
| 6073c635 | 2027-01-01, installed 22:08 | 114 | metering symbols higher |
| c1f5eeff | 2027-01-01, installed 22:06 | 114 | round zoom dial below the picture, button "Filters" in the corner |
| 1be94646 | 2027-01-01, installed 22:01 | 104 | shutter button 60 dp lower, all dials below the picture (goal 24) |
| 990822e3 | 2027-01-01, installed 21:56 | 103 | picture below the top bar, controls below the picture (goal 24), first version |
| be55fa45 | 2027-01-01, installed 21:45 | 97 | open gate video: controls kept inside the 4:3 picture (goal 23). Replaced by goal 24 |
| c2c2ba6d | 2027-01-01, installed 21:28 | 83 | front button always in the direction of the other buttons (goal 22) |
| 26933209, 7396e91e, 9ffa7d2d | 2027-01-01, 21:19 to 21:28 | | test builds for goal 22: new and old code with a simulated tilt, time measurement. Before them 6b694ce1 and 4ed7495c with a faulty simulation |
| e043472d | 2027-01-01, installed 20:54 | 84 | front RAW photos black in Lightroom (goal 21) |
| b865c6b9, 1d18b35a | 2027-01-01, before 20:54 | | the same with the right brightness, but not the second ISO field |
| 2d8dcba0 | 2026-12-27, installed 05:05 | 84 | page "Audio" (goal 20), writes the sound file again at each app start |
| 93ec3366 | 2026-12-27, before 05:05 | | page "Audio" with the real filter shapes. Before it one build with the right switch colours, without a checksum here |
| dfc0bb9d | 2026-12-27, from 04:43 | | page "Audio", header like the app's pages |
| c416a895 | 2026-12-27, from 04:43 | | page "Audio", first build |
| 1e7ac3b3 | 2026-12-27, 04:16 to 04:30 | | Flash mode with a light top bar (goal 19), final |
| de2faeb5 | 2026-12-27, 04:16 to 04:30 | | the same, menu dark under a light bar |
| 4d9f9c18 | 2026-12-27, 04:16 to 04:30 | | the same, light strip over the lens while a menu is open |
| 8ce64113 | 2026-12-27, installed 04:03 | | lens bar of the front camera at the right height |
| 74846501 | 2026-12-27, 03:46 to 04:03 | | Flash mode keeps full brightness after leaving the app |
| b363203a | 2026-12-27, installed 03:44 | | no more "Failed to open camera" on the front |
| e07a265d4865082c | 2026-12-27, installed 03:26 | 79 | crash at start on the front camera fixed |
| 1459b3bd | 2026-12-27, for about 5 minutes between 03:17 and 03:26 | | extra log lines to find that crash |
| 3bbe359a63f94d3d | 2026-12-27, built 03:07 to 03:14 | 78 | flash off after every switch (goal 17), one-tap flash (goal 18) |
| 6bca57b470d2aafd | 2026-12-27, built 02:52 to 03:05, not installed | 76 | front camera: LOG exposure, open gate, default quality, Flash mode |
| aa3123b2 | 2026-12-26, 23:25 to 23:50 | | front camera: High Resolution and 12-bit RAW |
| a7949c45 | 2026-12-26, from 23:04 | | front camera in Pro photo (goal 14) |
| 8a76147efa1269df | 2026-12-26, installed 20:10 | | red border while recording (goal 13) |
| 462cea67 | 2026-12-26, 20:07 | | the same, first build, no border visible |
| a8b15f7089349204 | 2026-12-26, installed 19:42 | | formats RAW+JPG and RAW (goal 12), fifth and final build |
| fdfa127c2bbaa78b | 2026-12-26, 19:30 to 19:46 | | test build that pretends the DNG is missing |
| d4eda5b090ca4e27 | 2026-12-26, tested from 17:43 | | renamed to x200u-camera-mod (goal 11) |
| e71ea297d88c5f6e | 2026-12-26, mounted 17:39 | | shot merge removed (goal 8). Not tested in this form |
| ad4e74b66c60f78c | 2026-12-26, 16:43 to 17:10 | | only Pro mode (goal 10), dark flash fixed |

## The user's app settings

Read from the copy of 2026-12-27, 04:20, put back at 04:27. On 2027-01-01 the settings were saved and put back again four times (the last copy is `/data/adb/x200u-camera-mod/debug/prefs_0101d`), but only the first row and the LOG switches were read again. When putting settings back, stop the app, check with `pidof` that it is gone, and compare the values after the next start. The settings from before all testing are in `bitdepth/prefs-before.xml`.

| Setting | Value |
|---|---|
| The app opens | on the rear camera in Pro photo, 14 mm (read on 2027-01-01 from `prefs_0101b`) |
| Pro photo | RAW (only the DNG), default resolution, automatic ISO, shutter and white balance, EV -0.7 on the rear and 0 on the front, flash off, one-tap flash on |
| Pro video | LOG and LUT on for front and rear, automatic ISO and shutter (the shutter is at 1/125 since the tests of 2027-01-01), EV 0, default quality 4K 60 fps on the rear and 4K 30 fps on the front |
| LOG switches | all processing steps off except sharpening and vignette correction (saved value 1111001, read on 2027-01-01) |
| Stabilisation | optical on, digital off |
| Sound of the shutter | off |
