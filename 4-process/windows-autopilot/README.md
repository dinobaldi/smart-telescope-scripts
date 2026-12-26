![windows-autopilot](../../docs/covers/windows-autopilot.png)

# windows-autopilot

*[Leggi in italiano](README.it.md)*

**Presses the buttons of the programs that only have buttons.**

## Why it is useful

Some very good astronomy programs have no commands and cannot be automated. This PowerShell module does what you would do: it reads the screen, clicks, waits. Buttons are found by their label and not by fixed coordinates, so moving or resizing the window is not a problem.

## How it works

1. **Read** - the OCR is already inside Windows, nothing to install.
2. **Click** - after half a second, so who is watching understands.
3. **Wait** - for a word ("Finished") or for the window to stop changing, always with a time limit.
4. **Be polite** - if someone touches mouse or keyboard it stops, and starts again after a minute of quiet.

## Quick start

Nothing to install.

```powershell
powershell -ExecutionPolicy Bypass -File example.ps1
```

## Make it work with your setup

**What you need.** Windows 10 or 11, a user logged in, the screen not locked, and the OCR language of the program installed in Windows.

| Your situation | What to do |
|---|---|
| Your program | change the title in `Wait-Window`: the stars mean "anything" |
| Your language | write the labels as you see them on YOUR screen |
| Icons without a label | `Invoke-Click $window X Y`, with the distance in pixels from the top left corner of the window |
| Slow computer | raise `-Seconds` and `-Minutes` |
| The program says nothing when it finishes | `Wait-Still` instead of `Wait-Text` |

**How you know that it works.** Watch it work once from beginning to end before leaving it alone.

Windows 10 and 11 with Windows PowerShell 5.1. It drives any program with visible labels. Check that the licence of the program allows automation.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

It comes from the scripts that press the buttons for me on my Windows computer. Of this tidied version I tested on Windows the loading and the reading of the labels, with their positions; **clicks and waits have not been repeated yet**: try the Notepad example first.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
