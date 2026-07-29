<#
  CampusConnect - one-click setup for Shreya's laptop
  ----------------------------------------------------
  WHAT THIS DOES (in order):
    1. Checks that Python and Git are installed
    2. Sets the Git author identity to Shreya
    3. Installs the Python dependencies
    4. Runs the 30 automated tests to prove the app works
    5. (Optional) Pushes the project to Shreya's GitHub

  HOW TO RUN:
    1. Copy the whole "assignment" folder onto Shreya's laptop.
    2. Open PowerShell, then run:
           cd "<path to the assignment folder>"
           powershell -ExecutionPolicy Bypass -File .\setup_on_shreya_laptop.ps1

  NOTE: When it pushes to GitHub, GitHub opens a browser window for Shreya
  to log in herself. This script never asks for or handles her password.
#>

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$app  = Join-Path $root "campusconnect"

function Say($msg, $color = "White") { Write-Host $msg -ForegroundColor $color }
function Ok($msg)   { Say "  [OK]   $msg" "Green" }
function Warn($msg) { Say "  [!]    $msg" "Yellow" }
function Fail($msg) { Say "  [X]    $msg" "Red" }

Say "`n=== CampusConnect setup ===`n" "Cyan"

# --- pick a python command -------------------------------------------------
$py = $null
foreach ($c in @("python", "py")) {
    if (Get-Command $c -ErrorAction SilentlyContinue) { $py = $c; break }
}

# --- 1. prerequisites ------------------------------------------------------
Say "Step 1 - Checking prerequisites" "Cyan"
if ($py) { Ok "Python found: $(& $py --version 2>&1)" }
else {
    Fail "Python is not installed. Get it from https://python.org (tick 'Add Python to PATH'), then re-run."
    return
}
if (Get-Command git -ErrorAction SilentlyContinue) { Ok "Git found: $(git --version)" }
else {
    Fail "Git is not installed. Get it from https://git-scm.com/download/win, then re-run."
    return
}

# --- 2. git identity -------------------------------------------------------
Say "`nStep 2 - Setting Git author identity" "Cyan"
Set-Location $root
git config user.name  "Shreya Patel"
git config user.email "Shreyabpatel@algomau.ca"
Ok "Commits are authored as Shreya Patel <Shreyabpatel@algomau.ca>"

# --- 3. dependencies -------------------------------------------------------
Say "`nStep 3 - Installing Python dependencies" "Cyan"
& $py -m pip install --quiet --upgrade pip
& $py -m pip install --quiet -r (Join-Path $app "requirements.txt")
Ok "Flask, SQLAlchemy and pytest installed"

# --- 4. run tests ----------------------------------------------------------
Say "`nStep 4 - Running the automated test suite" "Cyan"
Set-Location $app
& $py -m pytest -q -p no:warnings
if ($LASTEXITCODE -eq 0) { Ok "All tests passed - the app works on this laptop" }
else { Warn "Some tests failed - check the output above" }
Set-Location $root

# --- 5. push to GitHub (optional) -----------------------------------------
Say "`nStep 5 - Upload to GitHub (optional)" "Cyan"
Say "  Before this: log in to github.com AS SHREYA and create a NEW empty"
Say "  repository named 'campusconnect' (do NOT add a README or .gitignore)."
$do = Read-Host "  Push to GitHub now? (y/n)"
if ($do -eq "y") {
    $user = Read-Host "  Enter Shreya's GitHub username"
    if ($user) {
        git remote remove origin 2>$null
        git remote add origin "https://github.com/$user/campusconnect.git"
        Say "  A browser will open for Shreya to sign in to GitHub..." "Yellow"
        git push -u origin master
        git push origin --all
        Ok "Pushed. Repo: https://github.com/$user/campusconnect"
    } else { Warn "No username entered - skipped the push." }
} else {
    Warn "Skipped GitHub upload. You can run this script again anytime to push."
}

# --- done ------------------------------------------------------------------
Say "`n=== Done ===" "Cyan"
Say "To run the app for the demo:" "White"
Say "    cd `"$app`"" "Gray"
Say "    $py app.py    ->  open http://127.0.0.1:5000" "Gray"
Say "Logins:  admin@campus.edu / admin123   |   tina@campus.edu / 123456`n" "Gray"
