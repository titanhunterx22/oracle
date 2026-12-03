# ORACLE Creative Studio — self-contained Windows image engine

This is a **self-contained Windows application** for ORACLE's Creative Studio. It includes a private Python runtime, OpenVINO GenAI, OpenVINO Runtime, OpenVINO Tokenizers, and the required Python packages inside the application folder. **You do not need to install Python, pip, Node.js, or a development environment.**

## Hardware and model

- Runtime: OpenVINO GenAI 2026.4.1.0
- Companion engine: ORACLE 1.8.4
- Model: OpenVINO/stable-diffusion-v1-5-int8-ov
- Model format: Stable Diffusion 1.5, OpenVINO IR, INT8 compressed weights
- Initial output: 512 × 512, one image per generation
- Generation steps: 10, 15, 20, 25 or 30
- Device selection: first available OpenVINO GPU device (Intel Iris Xe where supported); otherwise CPU. If a GPU pipeline fails during generation, the app retries once on CPU.

The model weights are about 2.3 GB on Hugging Face and are not bundled in the Windows application. They download only after you choose **Prepare local engine** in ORACLE Creative Studio. The model download needs internet access. Image generation itself is local after setup.

## Install — no Python required

1. Download and extract ORACLE-Creative-Studio-Engine.zip completely. Do not run the installer from inside the ZIP preview.
2. Double-click Install-ORACLE-Creative-Studio.bat. It starts the PowerShell installer for you.
3. The installer copies the self-contained application to %LOCALAPPDATA%\Programs\ORACLE Creative Studio and adds **ORACLE Creative Studio** to your Windows Start Menu. It does not install Python or alter your PATH.
4. Open **ORACLE Creative Studio** from the Start Menu. Keep its PowerShell window open while using image generation; close the window or press Ctrl+C to stop the service.
5. Open the ORACLE dashboard in Microsoft Edge → **Creative Studio** → **Prepare local engine**. The model is downloaded once to %LOCALAPPDATA%\ORACLE\CreativeStudio.
6. Generate an image. ORACLE tries the Intel GPU first and falls back to CPU if required.

## HTTPS certificate handling

The companion configures Hugging Face downloads to use the Windows native certificate store through Truststore. This keeps normal HTTPS certificate verification enabled while allowing the application to recognise trusted roots already installed for Windows, including approved roots added by a managed network or security product. The bundled app does not disable TLS verification, does not ask you to change Wi-Fi, and does not require a separate Python installation. If the certificate authority presented by a network is not trusted by Windows itself, the connection will still be rejected; ORACLE will report that certificate error rather than bypassing verification.

The download uses the standard Hugging Face HTTP transport so the configured Windows trust context is consistently applied to the model download.

## Edge connection and security

OpenVINO does not run inside Edge. The extension communicates with this bundled Windows application at http://127.0.0.1:8765. The service binds only to IPv4 loopback and validates the Host header. Explicit Chromium extension Origins are required for preflight and state-changing POST requests. Edge/Chromium may omit Origin on an extension GET when the extension has host permission for this local endpoint, so read-only GET requests are also accepted without Origin only when the exact ORACLE client header is present and the Host is the local loopback service. Requests from ordinary webpages with a foreign Origin, and requests without the ORACLE marker, are rejected. The service does not enable wildcard CORS. The extension has a narrowly scoped host permission for this local port. No experimental Edge flags are required.

## Local files

- Application: %LOCALAPPDATA%\Programs\ORACLE Creative Studio
- Downloaded model and cache: %LOCALAPPDATA%\ORACLE\CreativeStudio\models
- Generated images and gallery metadata: %LOCALAPPDATA%\ORACLE\CreativeStudio\gallery

Updating the companion replaces only the application folder. It does not delete the separate model or gallery folders.

## Requirements and limitations

- Windows 10/11, 64-bit x86.
- Intel Iris Xe acceleration depends on the installed Intel graphics driver and OpenVINO GPU plugin. If it is unavailable or fails, CPU fallback is used; CPU generation may be slower.
- The Microsoft Visual C++ 2015–2022 x64 Redistributable may be required by OpenVINO. If the engine fails to start with a missing runtime DLL, install it from https://aka.ms/vs/17/release/vc_redist.x64.exe (administrator approval may be required).
- This first release supports text-to-image only. Image editing, inpainting, larger resolutions and multiple images per job are not enabled yet.
- Progress is shown as an activity indicator until generation completes because this pipeline's stable Python API does not expose reliable per-step progress.

## Model licence

The model is distributed under the CreativeML Open RAIL-M licence. Review its card and licence before use: https://huggingface.co/OpenVINO/stable-diffusion-v1-5-int8-ov.

## Troubleshooting

- **Cannot connect from Edge:** start ORACLE Creative Studio from the Start Menu and keep the window open. Confirm that no other process is using port 8765.
- **The application does not start:** check whether Windows reports a missing Microsoft Visual C++ runtime DLL. Install the x64 Redistributable from the link above if needed.
- **GPU not listed:** update the Intel Iris Xe driver from your laptop manufacturer or Intel. CPU fallback remains available.
- **SSL certificate verification failed:** this release uses Windows' trusted certificate store with HTTPS verification enabled. Check Windows date/time and whether an approved network/security certificate is installed in Windows. Do not disable certificate verification. If Windows itself does not trust the presented certificate, ask the network or device administrator for the approved CA certificate.
- **Model download interrupted:** press Prepare local engine again. The Hugging Face snapshot download reuses existing cached files.
- **Stop the service:** close its PowerShell window or press Ctrl+C.

The Windows application is built and smoke-tested in GitHub Actions. Actual GPU performance still depends on the target laptop's graphics driver.
