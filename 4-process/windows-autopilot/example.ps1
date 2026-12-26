# Example: Notepad writes a sentence and opens its menu by itself.
# Replace the titles and the labels with those of your astronomy program, in the
# language in which you see them on the screen.
#
# Author: Dino Baldi - MIT license
Import-Module "$PSScriptRoot\Autopilot.psm1" -Force

Start-Process notepad
$window = Wait-Window '*Notepad*' -Seconds 20     # in Italian the title is '*Blocco note*'
Send-Text $window 'Clear skies!'
Invoke-ClickText $window 'File'
Wait-Still $window -Seconds 3 -Minutes 1
Write-Host 'Done. Now try with your program.'
