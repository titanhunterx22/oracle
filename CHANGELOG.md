# ORACLE 1.9.1

- Fixed Native Messaging installation reliability by registering the Edge host explicitly through Windows reg.exe and reading the default registry value back after writing it.
- Validated the host manifest JSON, executable path and exact allowed extension origin before registration.
- Detects Edge's NativeMessagingUserLevelHosts policy when user-level host registration is disabled and reports the administrator-controlled blocker instead of claiming installation succeeded.
- Updated the installer to print the registry path, manifest path, host executable and extension origin after successful verification.

# ORACLE 1.9.0

- Integrated Creative Studio with Microsoft Edge Native Messaging: Edge automatically launches the local OpenVINO engine silently in the background when the browser starts or Creative Studio is opened.
- Added a self-contained Native Messaging host that verifies the calling extension ID, starts the engine without a visible console, waits for the loopback status endpoint, and exits while the engine continues independently.
- Added a per-user Edge Native Messaging registration installer with a strict extension-origin allow-list and no administrator requirement.
- Preserved the existing downloaded image model and gallery across updates; installers stop an older engine before replacing its application files.
- Added CI coverage for native-message framing, extension-origin allow-list enforcement, silent engine launch, and background service readiness.

# ORACLE 1.8.4

- Fixed Creative Studio model downloads on Windows systems where Python's bundled CA file does not include a certificate trusted by Windows.
- Configured Hugging Face Hub's HTTP client to verify HTTPS using the Windows native certificate store via Truststore; certificate verification remains enabled.
- Disabled the separate Xet transfer path so the configured trusted HTTP client is consistently used for model downloads.
- Added a packaged-app CI smoke test that verifies a real HTTPS request to the public Hugging Face model API using the Windows trust store.

# ORACLE 1.8.3

- Fixed Edge Creative Studio connection checks when Edge omits the Origin header on extension-originated GET requests covered by the extension's local host permission.
- Origin-less requests are accepted only for read-only GET endpoints with the exact ORACLE client header and loopback Host; OPTIONS and state-changing POST requests still require a recognised extension Origin.
- Added explicit companion engine version reporting and a CI test for the guarded Origin-less GET path.

# ORACLE 1.8.2

- Fixed Creative Studio's local-service origin validation to recognise Edge's extension origin forms as well as standard Chromium origins.
- Split connection rejection diagnostics so the companion window reports whether Edge's origin was unrecognised or the extension and companion versions do not match.
- Expanded the Windows companion smoke test to verify each supported extension-origin format before packaging.

# ORACLE 1.8.1

- Rebuilt the Windows Creative Studio companion as a self-contained PyInstaller application. The downloaded companion now includes its own private Python runtime, OpenVINO GenAI, OpenVINO Runtime, Tokenizers and required libraries; end users no longer need to install Python, pip or Node.js.
- Moved the companion packaging job to Windows CI and added a smoke test that launches the packaged executable, imports OpenVINO GenAI, enumerates runtime devices and verifies the localhost health endpoint before publishing the ZIP.
- Updated the Windows installer to copy the bundled application and create a Start Menu shortcut, while preserving model files and the image gallery during application updates.

# ORACLE 1.8.0

- Added Creative Studio for local text-to-image generation using OpenVINO GenAI and the OpenVINO INT8 Stable Diffusion 1.5 model.
- Added a Windows companion installer and loopback-only service. The service validates Chromium extension origins, the Host header and a client header; it does not use wildcard CORS or listen on the LAN.
- Added Intel GPU-first model initialisation with CPU fallback, single-image 512 × 512 generation, adjustable inference steps, optional negative prompts, progress status, PNG download and a local gallery.
- Added local Qwen image-prompt enhancement using the existing WebLLM model.
- Added a separate companion-engine build artifact, Python syntax checks and Creative Studio build-verification checks. No image-generation API or model weights are bundled into the extension.

# ORACLE 1.7.0

- Upgraded the basic tab list into a Smart Tab Manager with live tab counts, search, filters and sorting across browser windows.
- Added deterministic topic grouping and selected-tab grouping by website using native Chromium Tab Groups, while preserving existing groups and pinned tabs during automatic organisation.
- Added per-tab switch, pin/unpin, mute/unmute, duplicate and close actions, plus safe duplicate selection that protects active and pinned copies.
- Added named local workspaces that save the current window's webpages and restore only missing URLs; workspace data remains in browser-local storage.
- Added tab lifecycle refresh handling, responsive management controls and build checks for the Tab Groups permission and workspace/grouping logic.

# ORACLE 1.6.0

- Added a dedicated local Writing Assistant workspace with proofread, rewrite, clarity, shorten, expand, continue, email and academic editing workflows.
- Added tone, audience, format and custom-instruction controls, plus a separate editorial review with prioritised feedback and sentence-level suggestions.
- Added page-selection/page-text import, local draft autosave and recovery, character/word counts, copy, Knowledge Vault saving and an explicit apply/restore flow that protects the original draft.
- Added dedicated Qwen writing and writing-review prompts that preserve source details and avoid inventing facts, quotations or references.

# ORACLE 1.5.0

- Added Cross-tab Research: select up to five open webpages, ask a research question, and receive a local Qwen synthesis of consensus, disagreements, evidence quality and source-specific findings with [S1]–style citations and clickable source references.
- Added partial-read handling, duplicate-page detection, source links and Knowledge Vault report saving for multi-page research.
- Redesigned the in-page selected-text ORACLE orb with a polished purple-glass finish and a restrained hover response.

# ORACLE 1.4.2

- Removed the electric orb/lightning animations and custom neon chat thinking indicator. Restored the original orb and plain typing dots.

# ORACLE 1.4.1

- Added a futuristic electric aura and animated lightning arcs to the shared ORACLE orb while it is processing, analysing or responding.
- Added a compact chat thinking indicator that switches between THINKING and ANALYSING PAGE.
- Respects the system and ORACLE reduced-motion settings.

# ORACLE 1.4.0

- Routed page-analysis formats through local Qwen: quick and detailed analysis, key points, plain-language explanations, revision notes, fact analysis, flashcards and quizzes are now generated and reasoned about by the model instead of extractive sentence selection.
- Routed chat requests, selected-text actions, text assistant tasks, contextual definitions, translations and page summaries saved to the Knowledge Vault through local Qwen.
- Added task-specific prompts that request explanations, evidence, relationships, implications and limitations instead of simply repeating source text.
- Added AI-powered website overviews, contextual keyword/theme analysis and in-depth comparison of two open pages.
- Serialized inference requests through the shared offscreen runtime so chat, dashboard and page selection use one Qwen worker safely.
- Added structured AI output for interactive flashcards and multiple-choice quizzes, with readable-response fallback if the model returns malformed structured output.
- Moved WebLLM into one shared hidden offscreen document. Popup, dashboard and in-page tools use the same model worker, avoiding duplicate model sessions and visible helper tabs.
- Added the offscreen permission and build verification for the shared runtime. Dictionary retrieval, page extraction, reading statistics, links, find/highlight and tab operations remain deterministic local tools.

# ORACLE 1.3.0

- Expanded the offline English dictionary with Open English WordNet 2025+ (over 150,000 lexical forms and multiple senses per word).
- Added verified build-time dataset download and compact gzip alphabet shards, loaded on demand so ordinary pages do not parse the full dictionary.
- Added attribution and Princeton WordNet licence notices, and updated dictionary search and chat fallbacks.

# ORACLE 1.2.0

- Upgraded Local AI to Qwen 2.5 1.5B Instruct q4f32 with a 2K context and a longer response budget.
- Added model specifications and first-run status messaging to Settings.
- Added private local Knowledge Vault retrieval so Qwen can ground responses in your own saved notes.
- Refreshed the dashboard, chat, settings cards, navigation, popup and controls with a shared visual theme.

# ORACLE 1.1.0

- Replaced the Chrome-only Prompt API/Gemini Nano adapter with WebLLM, a shared Chromium implementation using WebGPU.
- Added a dedicated Web Worker so model loading and inference do not block the popup or dashboard UI.
- Added the Qwen 2.5 0.5B quantised model, first-run download progress, GPU availability checks, local model caching and clear unsupported-device errors.
- Added a reproducible Parcel build, build verification, and a GitHub Actions artifact containing a ready-to-install extension for Edge and Chrome.
- Updated model download permissions and extension CSP for the Hugging Face/MLC model files and WebAssembly runtime.
- Updated Edge/Chrome installation and privacy documentation. Page content and prompts remain local during inference; only model files are downloaded.

# ORACLE 1.0.6

- Restored the Chrome-only Local AI adapter using Chrome's built-in Prompt API and Gemini Nano.
- Removed Edge-specific AI setup and browser guidance; the extension is documented for Google Chrome again.

# ORACLE 1.0.3\n\n- Added optional Open English Wordnet fallback for words missing from the bundled glossary. Successful definitions are cached locally for offline reuse; only the requested word is sent to the dictionary service.\n

- Improved offline definitions with broader inflection handling (including common plural, past-tense and comparative forms) and local spelling suggestions for likely typos.

- Redesigned the full dashboard with a unified dark interface, clearer typography, structured navigation, consistent cards, improved forms and responsive layouts.
- Refined the popup with a compact brand header, clearer quick actions, improved chat surface and matching controls.
- Reorganised Settings into visual groups for appearance, shortcuts, privacy, permissions and local data management.
- Added a consistent icon treatment and refreshed all extension icon sizes to match the new visual identity.
- Preserved existing interactions, page-analysis behaviour, offline dictionary and local-only data handling.

# ORACLE 1.0.2

- Fixed page analysis so an empty or incomplete content-script response triggers the direct DOM extraction fallback.
- Improved extraction on article pages that render content in custom div-based layouts rather than standard paragraph tags.
- Added a 719-entry offline English glossary, bringing the combined built-in definition set to 784 entries. User-saved Vault definitions continue to take priority.
- Added a dedicated offline dictionary lookup to the dashboard's Text assistant.

Everything remains local to the browser. No dictionary or page content is sent to a server.
