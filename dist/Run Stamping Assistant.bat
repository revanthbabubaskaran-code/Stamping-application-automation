@echo off
rem Keep this launcher alongside each source and executable update.
rem The app's Clear previous application action preserves the signed-in browser.
rem It clears the selected CV, authorization/address files, and machine draft.
rem With Use different address selected, the address PDF supplies the applicant name too.
rem Machine data may come from a stamping transcription; portal upload can use another PDF.
rem Confirm draft saves the user-selected Office/Site and Site Dormant/Other mode for filling.
rem Confirm draft button acts as confirmation without a second review prompt.
rem Portal retry detects the final Submit/Edit page after manual navigation.
rem Both themes use larger fonts and stronger text contrast for visibility.
rem Page two shows row/field progress, waits for delayed portal rows, and speeds up text entry.
rem Login reloads refill saved credentials when the new form appears; CAPTCHA stays manual.
rem The same signed-in portal session is recognized on payment confirmation return.
rem The sign-in dropdown restores the last account used for portal work.
rem Windows gets a separate taskbar identity; Ctrl+Alt+Shift+R restores the app, with Ctrl+Alt+Shift+F12 as a fallback.
rem If Chromium is closed during a pending run, the assistant stops that worker after one error instead of retrying a dead session.
rem Errors use selectable copyable dialogs; right-click a selected document to copy its path.
rem One Start / new application button selects login or current-session reuse.
rem New application navigation pauses safely if a redirect to SBI payment is active.
rem Page two waits and rescans the live machine table, then confirms each row before moving on.
rem PDF machine rows use Online; only manually added machine rows show editable Previous Information fields.
rem An Other State certificate copy is reused for manual machine rows with the same certificate number.
rem PDF license numbers are separated from appended validity dates.
rem A- / A+ adjusts text from 75% to 150%, with 100% as the default.
setlocal
cd /d "%~dp0"
if exist "%~dp0dist\TN_Stamping_Assistant_v01.69.exe" (
    start "" "%~dp0dist\TN_Stamping_Assistant_v01.69.exe"
    exit /b 0
)
if exist "%~dp0TN_Stamping_Assistant_v01.69.exe" (
    start "" "%~dp0TN_Stamping_Assistant_v01.69.exe"
    exit /b 0
)
echo The stamping executable was not found.
echo Run build.ps1 first, or place this launcher beside TN_Stamping_Assistant_v01.69.exe.
pause
exit /b 1







