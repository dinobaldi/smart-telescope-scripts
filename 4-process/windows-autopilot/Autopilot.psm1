<#
Autopilot.psm1 - drive a Windows program that has no command line

Some excellent astronomy programs only have buttons. This module presses them for
you: it finds a button by READING its label on the screen (the OCR built into
Windows), clicks it, and waits until the program has finished. If somebody
touches the mouse or the keyboard, it politely steps aside.

    Import-Module .\Autopilot.psm1
    $w = Wait-Window '*My Program*' -Seconds 60
    Invoke-ClickText $w 'Open'
    Wait-Text $w 'Finished' -Minutes 30

It must run in Windows PowerShell 5.1 (the one included in Windows), in the
session of the user who is logged in: a program without a screen has nothing to
read. See example.ps1.

Author: Dino Baldi - MIT license
#>
Add-Type -AssemblyName System.Drawing, System.Windows.Forms, System.Runtime.WindowsRuntime

# The few functions of Windows that PowerShell does not offer directly
Add-Type @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class Native {
  delegate bool Visitor(IntPtr window, IntPtr data);
  [DllImport("user32.dll")] static extern bool EnumWindows(Visitor visitor, IntPtr data);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr window);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr window, StringBuilder text, int size);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window, out Box box);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint what, int x, int y, int data, IntPtr extra);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref LastInput info);
  [StructLayout(LayoutKind.Sequential)] struct LastInput { public uint Size; public uint Time; }
  [StructLayout(LayoutKind.Sequential)] public struct Box { public int Left, Top, Right, Bottom; }
  public static Dictionary<IntPtr, string> Windows() {
    var list = new Dictionary<IntPtr, string>();
    EnumWindows((w, d) => { if (IsWindowVisible(w)) { var t = new StringBuilder(512); GetWindowText(w, t, 512);
                            if (t.Length > 0) list[w] = t.ToString(); } return true; }, IntPtr.Zero);
    return list; }
  // milliseconds since the last movement of mouse or keyboard
  public static uint Idle() { var i = new LastInput(); i.Size = 8; GetLastInputInfo(ref i);
                              return unchecked((uint)Environment.TickCount - i.Time); }
}
"@
# Without this, on a screen set to 150% the coordinates would be wrong
[Native]::SetProcessDPIAware() | Out-Null

# ------------------------------------------------------- is somebody there? ---

# Our own clicks count as "input" too. So we write down when we made the last
# one: if the last input is more recent than that, it was a human being.
$script:LastMine = [Environment]::TickCount
function Set-Mine { $script:LastMine = [Environment]::TickCount }

function Wait-ForUser {
  <# If a person is using the computer, wait until it has been left alone for a minute. #>
  param([int]$QuietSeconds = 60)
  $mine = [Environment]::TickCount - $script:LastMine
  if ([Native]::Idle() + 1500 -ge $mine) { return }
  Write-Host "$(Get-Date -f HH:mm) somebody is using the computer: I wait"
  while ([Native]::Idle() -lt $QuietSeconds * 1000) { Start-Sleep 2 }
  Set-Mine
}

# ----------------------------------------------------------------- windows ---

function Get-AppWindow {
  <# First visible window whose title matches, for example '*Siril*'. #>
  param([Parameter(Mandatory)][string]$Title)
  foreach ($pair in [Native]::Windows().GetEnumerator()) {
    if ($pair.Value -like $Title) { return [pscustomobject]@{ Handle = $pair.Key; Title = $pair.Value } }
  }
}

function Wait-Window {
  param([Parameter(Mandatory)][string]$Title, [int]$Seconds = 60)
  $end = (Get-Date).AddSeconds($Seconds)
  while ((Get-Date) -lt $end) {
    $window = Get-AppWindow $Title
    if ($window) { return $window }
    Start-Sleep -Milliseconds 500
  }
  throw "The window '$Title' did not appear in $Seconds seconds"
}

function Get-Box($Window) {
  $box = New-Object Native+Box
  if (-not [Native]::GetWindowRect($Window.Handle, [ref]$box)) { throw "The window '$($Window.Title)' is gone" }
  $box
}

function Get-Picture($Window) {
  <# Photograph of the window as it is on the screen: nothing must cover it. #>
  [Native]::SetForegroundWindow($Window.Handle) | Out-Null
  Start-Sleep -Milliseconds 250
  $box = Get-Box $Window
  $picture = New-Object Drawing.Bitmap ($box.Right - $box.Left), ($box.Bottom - $box.Top)
  $canvas = [Drawing.Graphics]::FromImage($picture)
  $canvas.CopyFromScreen($box.Left, $box.Top, 0, 0, $picture.Size)
  $canvas.Dispose()
  $picture
}

# --------------------------------------------------- reading the screen (OCR) ---

$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.SoftwareBitmap, Windows.Foundation, ContentType = WindowsRuntime]
$script:Engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()

# The modern functions of Windows are asynchronous, and PowerShell 5.1 cannot
# wait for them: this converts them into tasks that can be waited for.
$script:AsTask = [WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
  $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Wait-Async($Operation, [Type]$Type) {
  $task = $script:AsTask.MakeGenericMethod($Type).Invoke($null, @($Operation))
  $task.Wait()
  $task.Result
}

function ConvertTo-Plain([string]$Text) {
  <# Lower case, no accents, no symbols: the OCR often gets those wrong. #>
  (($Text.Normalize([Text.NormalizationForm]::FormD) -replace '\p{Mn}', '') -replace '[^A-Za-z0-9 ]', '').Trim().ToLower()
}

function Read-Words([Drawing.Bitmap]$Picture) {
  <# Every word with its position. The picture is doubled first: the labels of
     the buttons are small, and the OCR was born for sheets of paper. #>
  $large = New-Object Drawing.Bitmap ($Picture.Width * 2), ($Picture.Height * 2)
  $canvas = [Drawing.Graphics]::FromImage($large)
  $canvas.InterpolationMode = 'HighQualityBicubic'
  $canvas.DrawImage($Picture, 0, 0, $large.Width, $large.Height)
  $canvas.Dispose()
  $memory = New-Object IO.MemoryStream
  $large.Save($memory, [Drawing.Imaging.ImageFormat]::Bmp)
  $large.Dispose()
  $memory.Position = 0
  $stream = [IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($memory)
  $decoder = Wait-Async ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $bitmap = Wait-Async ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $result = Wait-Async ($script:Engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
  $memory.Dispose()
  $number = 0
  foreach ($line in $result.Lines) {
    $number++
    foreach ($word in $line.Words) {
      $r = $word.BoundingRect
      [pscustomobject]@{ Line = $number; Text = (ConvertTo-Plain $word.Text)
                         Left = $r.X / 2; Top = $r.Y / 2; Right = ($r.X + $r.Width) / 2; Bottom = ($r.Y + $r.Height) / 2 }
    }
  }
}

function Find-Text {
  <# Centre of the text inside the window, or nothing if it is not there. #>
  param([Parameter(Mandatory)]$Window, [Parameter(Mandatory)][string]$Text)
  $picture = Get-Picture $Window
  $words = @(Read-Words $picture)
  $picture.Dispose()
  $wanted = @((ConvertTo-Plain $Text) -split '\s+')
  # The words must be one after the other on the same line. I return the centre
  # of THESE words and not of the line: on one line there may be three buttons.
  for ($i = 0; $i -le $words.Count - $wanted.Count; $i++) {
    $group = @($words[$i..($i + $wanted.Count - 1)])
    $same = $true
    for ($k = 0; $k -lt $wanted.Count; $k++) {
      if ($group[$k].Text -ne $wanted[$k] -or $group[$k].Line -ne $group[0].Line) { $same = $false }
    }
    if ($same) {
      return [pscustomobject]@{ X = [int](($group[0].Left + $group[-1].Right) / 2)
                                Y = [int](($group[0].Top + $group[0].Bottom) / 2) }
    }
  }
}

# ----------------------------------------------------------------- actions ---

function Invoke-Click {
  <# Click at a position measured from the top left corner of the window. #>
  param([Parameter(Mandatory)]$Window, [Parameter(Mandatory)][int]$X, [Parameter(Mandatory)][int]$Y)
  Wait-ForUser
  [Native]::SetForegroundWindow($Window.Handle) | Out-Null
  $box = Get-Box $Window
  [Native]::SetCursorPos($box.Left + $X, $box.Top + $Y) | Out-Null
  Start-Sleep -Milliseconds 500      # who is watching sees what is about to happen
  [Native]::mouse_event(2, 0, 0, 0, [IntPtr]::Zero)
  Start-Sleep -Milliseconds 60
  [Native]::mouse_event(4, 0, 0, 0, [IntPtr]::Zero)
  Set-Mine
}

function Invoke-ClickText {
  <# Read the window until the label appears, then click it. #>
  param([Parameter(Mandatory)]$Window, [Parameter(Mandatory)][string]$Text, [int]$Seconds = 20)
  $place = Wait-Text $Window $Text -Minutes ($Seconds / 60)
  Invoke-Click $Window $place.X $place.Y
}

function Send-Text {
  <# Write in the active box. Through the clipboard: SendKeys misinterprets
     characters like + ( ) % that are common in file names. #>
  param([Parameter(Mandatory)]$Window, [Parameter(Mandatory)][string]$Text)
  Wait-ForUser
  [Native]::SetForegroundWindow($Window.Handle) | Out-Null
  Set-Clipboard -Value $Text
  [Windows.Forms.SendKeys]::SendWait('^a')
  [Windows.Forms.SendKeys]::SendWait('^v')
  Set-Mine
}

function Wait-Text {
  <# Wait for a word like "Finished". Always with a limit: a program that hangs
     must not block the whole night. #>
  param([Parameter(Mandatory)]$Window, [Parameter(Mandatory)][string]$Text, [double]$Minutes = 10)
  $end = (Get-Date).AddMinutes($Minutes)
  do {
    $place = Find-Text $Window $Text
    if ($place) { return $place }
    Start-Sleep 1
  } while ((Get-Date) -lt $end)
  throw "I did not find '$Text' in $([math]::Round($Minutes, 1)) minutes"
}

function Wait-Still {
  <# For programs that do not say when they have finished: wait until the window
     stops changing for a while. #>
  param([Parameter(Mandatory)]$Window, [int]$Seconds = 15, [double]$Minutes = 30)
  $end = (Get-Date).AddMinutes($Minutes)
  $before, $since = '', (Get-Date)
  while ((Get-Date) -lt $end) {
    $picture = Get-Picture $Window
    $tiny = New-Object Drawing.Bitmap $picture, 64, 64      # small changes, like a blinking cursor, vanish
    $sum = New-Object Text.StringBuilder
    foreach ($y in 0..15) { foreach ($x in 0..15) { [void]$sum.Append([int]($tiny.GetPixel($x * 4, $y * 4).GetBrightness() * 20)) } }
    $picture.Dispose(); $tiny.Dispose()
    if ($sum.ToString() -ne $before) { $before, $since = $sum.ToString(), (Get-Date) }
    elseif (((Get-Date) - $since).TotalSeconds -ge $Seconds) { return }
    Start-Sleep 1
  }
  throw "The window was still changing after $Minutes minutes"
}

Export-ModuleMember -Function Get-AppWindow, Wait-Window, Find-Text, Wait-Text, Wait-Still, Invoke-Click, Invoke-ClickText, Send-Text, Wait-ForUser
