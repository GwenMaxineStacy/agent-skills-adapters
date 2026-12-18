#Requires -Version 5.1
<#
.SYNOPSIS
  Human-in-the-loop reproduction loop (Windows PowerShell 5.1 / 7+ counterpart
  to hitl-loop.template.sh).
.DESCRIPTION
  Copy this file, edit the steps below, and run it:
    pwsh -File hitl-loop.template.ps1
    # or: powershell -ExecutionPolicy Bypass -File hitl-loop.template.ps1
  At the end, captured values are printed as KEY=VALUE for the agent to parse.
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Invoke-Step {
    param([Parameter(Mandatory)][string]$Instruction)
    Write-Host ""
    Write-Host ">>> $Instruction"
    [void](Read-Host "    [Enter when done]")
}

function Invoke-Capture {
    param([Parameter(Mandatory)][string]$Question)
    Write-Host ""
    Write-Host ">>> $Question"
    return (Read-Host "    >")
}

# --- edit below ---------------------------------------------------------

Invoke-Step "Open the app at http://localhost:3000 and sign in."

$ERRORED = Invoke-Capture "Click the 'Export' button. Did it throw an error? (y/n)"

$ERROR_MSG = Invoke-Capture "Paste the error message (or 'none'):"

# --- edit above ---------------------------------------------------------

Write-Host ""
Write-Host "--- Captured ---"
Write-Host "ERRORED=$ERRORED"
Write-Host "ERROR_MSG=$ERROR_MSG"
