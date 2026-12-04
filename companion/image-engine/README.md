# ORACLE 1.9.1 — integrated Windows background companion

ORACLE 1.9.1 removes the need to manually open a Command Prompt or PowerShell window for Creative Studio. Microsoft Edge starts the local image engine silently through its Native Messaging host.

The companion contains two self-contained Windows executables:

- **ORACLE-Creative-Studio.exe** — OpenVINO GenAI image-generation service.
- **ORACLE-Creative-Studio-Native-Host.exe** — a small Native Messaging launcher. Edge starts it on demand; it starts the image engine without a visible console, replies to Edge, and exits. The image engine continues independently in the background.

You do not need to install Python, pip, Node.js, or a development environment.

## Install once

1. Download and extract the complete ORACLE-Creative-Studio-Engine-1.9.1.zip.
2. Double-click Install-ORACLE-Creative-Studio.bat.
3. When the installer asks for the Edge ORACLE extension ID, press **Enter** to use the default ID for the current ORACLE unpacked extension. Only type a different ID if the ID shown at edge://extensions is different.
4. Let the installer finish.
5. Close all Microsoft Edge windows and reopen Edge.

The installer copies the self-contained engine, validates the Native Messaging host manifest, registers it using Windows reg.exe, reads the registry entry back to verify it, and registers it under the current Windows user at HKCU\Software\Microsoft\Edge\NativeMessagingHosts\com.oracle.creative_studio. It does not require administrator access. The manifest allows only the specified ORACLE extension ID.

After installation, Edge starts the Creative Studio engine automatically at browser startup. Opening Creative Studio or pressing **Check connection** also triggers startup on demand. No terminal window or Start Menu launcher is required.

## Update from an earlier ORACLE version

1. Update the unpacked ORACLE extension files in the same existing folder and reload ORACLE at edge://extensions.
2. Extract the new 1.9.1 companion ZIP.
3. Double-click Install-ORACLE-Creative-Studio.bat and press Enter to accept the default extension ID.
4. Close and reopen Edge.

The installer stops an older image-engine process before replacing its application files. Your downloaded model and generated-image gallery remain in %LOCALAPPDATA%\ORACLE\CreativeStudio.

## Hardware and model

- Runtime: OpenVINO GenAI 2026.4.1.0
- Model: OpenVINO/stable-diffusion-v1-5-int8-ov
- Format: Stable Diffusion 1.5, OpenVINO IR, INT8 compressed weights
- Initial output: 512 × 512, one image per generation
- Generation steps: 10, 15, 20, 25 or 30
- Device selection: first available OpenVINO GPU device (Intel Iris Xe where supported); otherwise CPU. If GPU initialisation fails, the application falls back to CPU.

The model weights are about 2.3 GB on Hugging Face and are not bundled in the Windows application. They download only after you choose **Prepare local engine** in ORACLE Creative Studio. The model download needs internet access. Image generation itself is local after setup.

## HTTPS certificate handling

The companion configures Hugging Face downloads to use the Windows native certificate store through Truststore. This keeps normal HTTPS certificate verification enabled while allowing the application to recognise trusted roots already installed for Windows. The bundled app does not disable TLS verification or require a Wi-Fi change.

## Edge Native Messaging and security

The extension uses chrome.runtime.sendNativeMessage with the exact host name com.oracle.creative_studio. Microsoft Edge launches the native host as a separate process and communicates over standard input/output using length-prefixed UTF-8 JSON. The native host checks the calling extension origin against the installed extension ID before starting the engine.

The installer registers the host only for the current Windows user and stops with a clear error if Edge policy disables user-level Native Messaging. The host manifest's allowed_origins contains a single exact chrome-extension://<extension-id>/ origin; no wildcard origins are used. The image service remains bound to 127.0.0.1, validates its loopback Host and ORACLE client marker, and keeps explicit extension-Origin validation for state-changing requests.

The local engine is independent of Edge after startup. Closing Edge does not necessarily stop an image that is already running; it remains available for the next Edge session. Rebooting Windows stops it normally.

## Local files

- Application: %LOCALAPPDATA%\Programs\ORACLE Creative Studio
- Native Messaging host registration: HKCU\Software\Microsoft\Edge\NativeMessagingHosts\com.oracle.creative_studio
- Downloaded model and cache: %LOCALAPPDATA%\ORACLE\CreativeStudio\models
- Generated images and gallery metadata: %LOCALAPPDATA%\ORACLE\CreativeStudio\gallery
- Background engine log: %LOCALAPPDATA%\ORACLE\CreativeStudio\engine.log

Updating the companion replaces only the application folder. Model and gallery data are stored separately.

## Requirements and limitations

- Windows 10/11, 64-bit x86.
- Microsoft Edge with the ORACLE unpacked extension enabled.
- The Native Messaging allow-list must match the extension ID shown in edge://extensions. If the ID differs from the default, enter the actual ID when the installer prompts.
- Intel Iris Xe acceleration depends on the installed Intel graphics driver and OpenVINO GPU plugin. If unavailable, CPU fallback is used; CPU generation may be slower.
- The Microsoft Visual C++ 2015–2022 x64 Redistributable may be required by OpenVINO.

## Troubleshooting

- **Native host not found:** rerun Install-ORACLE-Creative-Studio.bat, confirm the extension ID, then fully close and reopen Edge.
- **Creative Studio did not start:** inspect %LOCALAPPDATA%\ORACLE\CreativeStudio\engine.log.
- **An older engine is still running:** close all Edge windows, rerun the 1.9.1 installer, and reopen Edge.
- **SSL certificate verification failed:** ORACLE uses Windows' trusted certificate store with HTTPS verification enabled. Do not disable certificate verification.
- **GPU not listed:** update the Intel Iris Xe driver. CPU fallback remains available.

