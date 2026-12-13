# Research notes

Working notes kept during the project, in the order the work happened. They record what was tried on the real
firmware, what the camera showed, and why each decision was made. Tags used throughout: **[V]** verified with a tool on
the firmware file, **[I]** inference, **[H]** seen on the camera, **[?]** unknown.

Paths such as `/path/to/workspace/...`, `w/...` or `workspace/...` refer to the original development workspace; build
numbers (`v1`..`v23`, `p25`..`p131`) are the successive test builds.

| Note | Topic |
|---|---|
| [E-PL8_1.1_firmware_findings.md](E-PL8_1.1_firmware_findings.md) | container, OSD block, bitmap / string formats |
| [E-PL8_flash_attempts.md](E-PL8_flash_attempts.md) | first probes, the SD update route |
| [E-PL8_string_rename_v4.md](E-PL8_string_rename_v4.md) | film names in 34 language tables |
| [E-PL8_v5_strip_icons.md](E-PL8_v5_strip_icons.md) | canister icons for the art-filter families |
| [E-PL8_HANDOFF.md](E-PL8_HANDOFF.md) | consolidated state after the UI layer (formats, toolkit, open questions) |
| [E-PL8_tone_curves.md](E-PL8_tone_curves.md) | image pipeline: tone curves, colour lists, side-effect removal, Watercolor wash, KODAK GOLD, emulator, disassembler |
| [E-PL8_art_thumbnails.md](E-PL8_art_thumbnails.md) | Art-menu thumbnails (C3D icon sheets in the common block) |
| [E-PL8_live_view_fps.md](E-PL8_live_view_fps.md) | live-view frame-rate rules |
| [E-PL8_calibration.md](E-PL8_calibration.md) | colour calibration rounds 1-10 |
| [E-PL8_film_luts.md](E-PL8_film_luts.md) | film LUT sources and the calibration targets |
| [E-PL8_art_menu_versions.md](E-PL8_art_menu_versions.md) | art versions II / III as ISO 400 / 800 |
| [E-PL8_iso_lock.md](E-PL8_iso_lock.md) | ISO lock per art version on the ART dial |
| [E-PL8_frame_date_strip.md](E-PL8_frame_date_strip.md) | Frame effect engine: Instant (formerly Polaroid) frames, Quartz Date, Film Edge, Light Leak, Expired Film, Halation, paper colours |
| [E-PL8_p121_effect_icons_languages.md](E-PL8_p121_effect_icons_languages.md) | effect icons for new values, CJK / Thai names |
| [E-PL8_p122_strip_liveview.md](E-PL8_p122_strip_liveview.md) | 13-item effect strip, live view, olive Film Edge speed (p131 = release) |
