# Third-party notices

This source overlay contains original C# and documentation and the Apache-2.0 license text. Unity is proprietary and must be installed separately. OpenXR, Meta packages and future AI models, fonts, avatars and media have independent terms; verify each license and record versions and provenance before distribution. No third-party models or media are bundled.

## Planned open-source distribution

Unity and necessary XR platform components are accepted proprietary exceptions. OpenXR open-source components, sherpa-onnx (Apache-2.0), whisper.cpp (MIT) and llama.cpp (MIT candidate; verify pinned release) are candidates, not bundled dependencies. Verify every transitive package, vendor extension, font and model. The Meta Quest operating system and vendor runtime remain proprietary. No media or model weights are authorized for distribution at this time.

## Optional graphical browser

OpenWebView (MIT), Reid Persson, pinned source 9b7aa413bce9e186fd9277e8bcf193ae48fcf665: https://github.com/rwpersson/OpenWebView-Unity . The source is not redistributed here. The local installer applies VITQRA-specific changes. Preserve upstream notices and review native libraries and Android WebView platform terms before distribution.

## Source evidence reviewed 2026-12-13

| Component | Git commit | Top-level license | SHA-256 of license file |
| --- | --- | --- | --- |
| llama.cpp | 9c003a97ab34a69cc49243f9b02014038205ffae | MIT | 94f29bbed6a22c35b992c5c6ebf0e7c92f13b836b90f36f461c9cf2f0f1d010d |
| sherpa-onnx | 17d5f144035fb35e13b787445fd3a0100998aa5a | Apache-2.0 | cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30 |
| OpenWebView | 9b7aa413bce9e186fd9277e8bcf193ae48fcf665 | MIT | eb0fa480604c4c9ccc703ca5cae237f8a917b87a236676094712da24f352c6b6 |

OpenWebView 0.1.0 includes IUnityGraphics.h, IUnityGraphicsVulkan.h and IUnityInterface.h under the Unity Companion License for Unity-dependent projects. Keep those headers and their notices intact. The package LICENSE.md matches the root MIT license. No prebuilt .so, .aar, .jar, .dll or .a was found in the pinned package tree. Preserve upstream license texts when distributing applicable components. This inventory does not cover transitive dependencies, platform terms, model licenses or built binaries.
