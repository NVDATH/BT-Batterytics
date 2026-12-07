# plan-02 — BT-Batterytics 2.0.0 (handoff for the next chat)

## Goal

Finish the 2.0.0 release (1.0.0 users exist), then announce the add-on on its groups.io group once the 2.0.0 update is live on the add-on store.

## Upload again at the start of the next chat

- The add-on source of 2.0 (`btBatterytics-*.md` with all `.py` files) — still not in the project (see plan-01).
- The current `readme*.md` files, `.po` files (the ones delivered in this chat, after the user applied them) and the new `.pot` if it was regenerated.

## Done in this chat

1. Readme translations updated 1.0 -> 2.0: six patch files `patch_readme_<lang>.md` (th, pt_BR, ru, uk, vi, zh_CN), 23 patches each, validated with the real `applyGitDiff.py` under Python 2.7 and structure-checked against `readme_en.md` (376 lines). Status: user to apply and report. Also added the missing `chargingCase.wav` credit line that every 1.0 translation lacked.
2. `.po` files for the six languages, delivered as FULL files (`locale/nvda_<lang>.po`): built from the new `btBatterytics.pot` (289 entries), all existing translations kept unchanged, 41 new entries translated, 3 obsolete entries dropped (old description, old 1.0 changelog, "To move cycles, choose Manual..."). Header: Project-Id-Version 2.0.0, Last-Translator "Claude (Anthropic), for NVDATH". Status: not yet applied by the user.

## Decisions and open points

- Terms fixed for UI and readme (keep in sync): th ระดับเสียง (เฉลี่ย) / บันทึกย่อ; pt_BR Volume (méd.) / Nota; ru Громкость (ср.) / Заметка; uk Гучність (серед.) / Нотатка; vi Âm lượng (TB) / Ghi chú; zh_CN 音量（平均）/ 备注.
- Two msgids contain "10% or" and "20% for ... 80% for": xgettext flags them `python-format` ("% o", "% f"). In the `.po` files they carry `#, no-python-format` so `msgfmt -c` does not demand those specifiers. Cleaner fix for the source, when the code is next touched: add `# xgettext:no-python-format` above those two `_()` calls (or reword). Not done: no change to code in this chat.
- `msgfmt` was not available in the sandbox. Checked instead: placeholders `{...}`, leading/trailing newlines, tab + shortcut, presence of `&` mnemonics, compile to .mo with polib. Please run the add-on build once (it runs msgfmt) to confirm.
- pt_BR mnemonics: the new settings items use `&o` (audio volume) and `d&ados` (data folder) to avoid clashing with existing `&v` and `&p` in the same panel. The other languages append `(&X)` with the English letter. The remaining duplicates (`d`, `t` in the settings panel) were already there in English.

## Next steps

1. **Bump the last tested NVDA version to 2026.3.2** (user will edit `buildVars.py`). The "Tested up to: `2026.3.1`" line in `readme_en.md` and the six translated readmes should follow; ask if a patch is wanted. The `.po`/.pot are not affected.
2. DONE in the next message of this chat: groups.io announcement drafted (v2.0 text, first introduction). Facts found: the store page (checked when drafting) still listed 1.0.0, published Nov 21, 2026, last tested 2026.3.1; the 2.0.0 update was not live yet. Post it when 2.0.0 shows on the store page. groups.io Markdown: members can choose a Markdown editor in Account > Preferences > Editor Preference; groups set to Plain Text Only are not verified, so the draft stays readable as plain text.
3. Analysis of the user's real data (the user is waiting for results, then wants the analysis formulas adjusted; from plan-01 step 2): Rose oscillates, 1-minute checks, alerts fire repeatedly; look at the NVDA log and the `.jsonl` before changing code; a hysteresis rule is only a hypothesis.
4. Question raised by the user: the readings `.jsonl` seems to hold lines for every device even when not connected. By the readme and tests this is by design for a device that was seen connected once (status `s`=2, last level kept) plus a line every 30 minutes with no change, and Bluetooth LE devices have status 1 (unknown) and are recorded like connected ones. Unverified against the code (source not available in this chat). Candidate change, needs the user's decision and the source: while a device is disconnected write only the change line (no 30-minute line). Ask which `s` values and spacing the user sees in the file.
5. Optional (plan-01): warm-up scan after NVDA starts; readings in the Export menu.

## Tests still to run (by hand)

- Apply each `patch_readme_<lang>.md` in Notepad++ to the open readme: expect "Applied 23 patches"; headings now line up with `readme_en.md`.
- Replace the six `.po` files, build the add-on, switch NVDA to each language and check: settings panel (new check boxes, Open the data folder..., minutes field), Cycle note (Control+Shift+N), Export menu (Include notes about the values), Volume (avg) and Note columns, report with volume on/off and muted.
- From plan-01: upgrade from a real 1.0.0 install; export in all six formats; volume with the older pycaw; detailed readings file names after a rename; Rose with 1-minute checks.
