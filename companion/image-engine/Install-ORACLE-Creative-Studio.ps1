param(
    [string]$ExtensionId = ""
)

$ErrorActionPreference = "Stop"
$NativeHostName = "com.oracle.creative_studio"
$DefaultExtensionId = "bfjcemigihpeohiihfoaabfklpcjipnh"

Write-Host ""
Write-Host "  ORACLE 1.9.0 - BACKGROUND CREATIVE STUDIO" -ForegroundColor Cyan
Write-Host "  No Command Prompt window. Edge starts the image engine automatically." -ForegroundColor DarkCyan
Write-Host ""

$PayloadEngine = Join-Path $PSScriptRoot "ORACLE-Creative-Studio"
$PayloadExe = Join-Path $PayloadEngine "ORACLE-Creative-Studio.exe"
$PayloadNativeHost = Join-Path $PSScriptRoot "ORACLE-Creative-Studio-Native-Host.exe"
if (-not (Test-Path $PayloadExe)) {
    throw "The bundled Creative Studio engine is missing. Extract the complete ORACLE 1.9.0 ZIP before running this installer."
}
if (-not (Test-Path $PayloadNativeHost)) {
    throw "The ORACLE Native Messaging host is missing. Extract the complete ORACLE 1.9.0 ZIP before running this installer."
}

if ([string]::IsNullOrWhiteSpace($ExtensionId)) {
    $ExtensionId = Read-Host "Edge ORACLE extension ID (press Enter to use the detected ORACLE ID: $DefaultExtensionId)"
    if ([string]::IsNullOrWhiteSpace($ExtensionId)) {
        $ExtensionId = $DefaultExtensionId
    }
}
$ExtensionId = $ExtensionId.Trim().ToLowerInvariant()
if ($ExtensionId -notmatch '^[a-p]{32}$') {
    throw "The Edge extension ID must be 32 characters using letters a-p. Open edge://extensions and copy the ID shown under ORACLE."
}

$InstallRoot = Join-Path $env:LOCALAPPDATA "Programs\ORACLE Creative Studio"
$InstalledEngine = Join-Path $InstallRoot "ORACLE-Creative-Studio"
$NativeHostExe = Join-Path $InstallRoot "ORACLE-Creative-Studio-Native-Host.exe"
$NativeHostConfig = Join-Path $InstallRoot "oracle-native-host-config.json"
$NativeHostManifest = Join-Path $InstallRoot "com.oracle.creative_studio.json"

Write-Host "Stopping any older Creative Studio engine before updating…" -ForegroundColor Cyan
Get-Process -Name "ORACLE-Creative-Studio" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Get-Process -Name "ORACLE-Creative-Studio-Native-Host" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 400

New-Item -ItemType Directory -Force -Path $InstallRoot | Out-Null
Write-Host "Installing the self-contained image engine and Native Messaging host…" -ForegroundColor Cyan
if (Test-Path $InstalledEngine) {
    Remove-Item -LiteralPath $InstalledEngine -Recurse -Force
}
Copy-Item -Path $PayloadEngine -Destination $InstallRoot -Recurse -Force
Copy-Item -Path $PayloadNativeHost -Destination $NativeHostExe -Force

$Config = @{
    extension_id = $ExtensionId
    host_name = $NativeHostName
    version = "1.9.0"
}
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText(
    $NativeHostConfig,
    ($Config | ConvertTo-Json -Depth 4),
    $Utf8NoBom
)

# Microsoft Edge uses the standard chrome-extension:// origin format in
# Native Messaging host manifests. The extension ID is an exact allow-list;
# wildcards are not used.
$HostManifest = @{
    name = $NativeHostName
    description = "ORACLE 1.9.0 background Creative Studio launcher"
    path = $NativeHostExe
    type = "stdio"
    allowed_origins = @("chrome-extension://$ExtensionId/")
}
[System.IO.File]::WriteAllText(
    $NativeHostManifest,
    ($HostManifest | ConvertTo-Json -Depth 5),
    $Utf8NoBom
)

$RegistryPath = "Software\Microsoft\Edge\NativeMessagingHosts\$NativeHostName"
$RegistryKey = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($RegistryPath)
if (-not $RegistryKey) {
    throw "Windows could not register the ORACLE Native Messaging host."
}
try {
    $RegistryKey.SetValue("", $NativeHostManifest, [Microsoft.Win32.RegistryValueKind]::String)
} finally {
    $RegistryKey.Close()
}

# Remove the old visible Start Menu launcher. Edge now starts the service in
# the background; users no longer need to open a terminal window manually.
$ShortcutPath = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\ORACLE Creative Studio.lnk"
if (Test-Path $ShortcutPath) {
    Remove-Item -LiteralPath $ShortcutPath -Force
}

$MissingVCRuntime = @(
    (Join-Path $env:WINDIR "System32\vcruntime140.dll"),
    (Join-Path $env:WINDIR "System32\msvcp140.dll")
) | Where-Object { -not (Test-Path $_) }
if ($MissingVCRuntime.Count -gt 0) {
    Write-Warning "The Microsoft Visual C++ x64 runtime may be missing. If the background engine fails to start, ask your administrator to install the Microsoft Visual C++ 2015-2022 Redistributable: https://aka.ms/vs/17/release/vc_redist.x64.exe"
}

Write-Host ""
Write-Host "Installation complete." -ForegroundColor Green
Write-Host "Native Messaging host registered for Microsoft Edge." -ForegroundColor Green
Write-Host "Extension ID: $ExtensionId"
Write-Host "Edge will now start Creative Studio silently in the background." -ForegroundColor Green
Write-Host "No Python, Start Menu shortcut, Command Prompt or PowerShell window is needed."
Write-Host "Your existing model files and generated gallery have been preserved under %LOCALAPPDATA%\ORACLE\CreativeStudio."
Write-Host ""
Write-Host "Close all Edge windows and reopen Edge once to activate automatic startup." -ForegroundColor Yellow
Write-Host "You can also open ORACLE Creative Studio and select Check connection; ORACLE will start it automatically."
Write-Host ""
