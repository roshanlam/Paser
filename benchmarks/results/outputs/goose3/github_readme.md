microsoft/markitdown: Python tool for converting files and office documents to Markdown.

MarkItDown is a lightweight Python utility for converting various files to Markdown for use with LLMs and related text analysis pipelines. To this end, it is most comparable to textract, but with a focus on preserving important document structure and content as Markdown (including: headings, lists, tables, links, etc.) While the output is often reasonably presentable and human-friendly, it is meant to be consumed by text analysis tools -- and may not be the best option for high-fidelity document conversions for human consumption.

MarkItDown currently supports the conversion from:

Markdown is extremely close to plain text, with minimal markup or formatting, but still provides a way to represent important document structure. Mainstream LLMs, such as OpenAI's GPT-4o, natively "speak" Markdown, and often incorporate Markdown into their responses unprompted. This suggests that they have been trained on vast amounts of Markdown-formatted text, and understand it well. As a side benefit, Markdown conventions are also highly token-efficient.

MarkItDown requires Python 3.10 through 3.14. It is recommended to use a virtual environment to avoid dependency conflicts.

With the standard Python installation, you can create and activate a virtual environment using the following commands:

If using , you can create a virtual environment with:

If you are using Anaconda, you can create a virtual environment with:

To install MarkItDown, use pip: . Alternatively, you can install it from the source:

Or use to specify the output file:

You can also pipe content:

MarkItDown has optional dependencies for activating various file formats. Earlier in this document, we installed all optional dependencies with the option. However, you can also install them individually for more control. For example:

will install only the dependencies for PDF, DOCX, and PPTX files.

At the moment, the following optional dependencies are available:
• Installs dependencies for audio transcription of wav and mp3 files

MarkItDown also supports 3rd-party plugins. Plugins are disabled by default. To list installed plugins:

To find available plugins, search GitHub for the hashtag . To develop a plugin, see .

The plugin adds OCR support to PDF, DOCX, PPTX, and XLSX converters, extracting text from embedded images using LLM Vision — the same / pattern that MarkItDown already uses for image descriptions. No new ML libraries or binary dependencies required.

Pass the same and you would use for image descriptions:

If no is provided the plugin still loads, but OCR is silently skipped and the standard built-in converter is used instead.

Azure Content Understanding provides higher-quality conversion with structured field extraction (YAML front matter), multi-modal support (documents, images, audio, video), and configurable analyzers.

Content Understanding is ideal when you need capabilities beyond what built-in or Document Intelligence converters provide:
• Audio and video files — CU is the only option for video, and the higher-quality cloud option for audio. Built-in converters have no video support and only basic audio transcription.
• Structured field extraction — Prebuilt or custom-built analyzers extract domain-specific fields (invoice amounts, receipt dates, contract clauses) serialized as YAML front matter. Neither built-in nor Doc Intel integration exposes fields.
• Higher-quality document extraction — Cloud-based layout analysis and OCR for scanned PDFs, complex tables, and multi-page documents.
• Single API for all modalities — One handles documents, images, audio, and video with automatic analyzer routing.

The endpoint can also be set once in the environment, so callers only need :

When is set, the converter automatically scopes it to compatible file types based on the analyzer's modality. Incompatible types (e.g., audio files with a document analyzer) auto-route to default prebuilt analyzers.

Cost note: Each call for a CU-routed format is a billable Azure API call. Use to restrict which formats route to CU:

More information about Azure Content Understanding can be found here.

To use Microsoft Document Intelligence for conversion:

The endpoint can also be set once in the environment, so callers only need :

If is not set, MarkItDown uses .

Select a model, configure analysis add-ons, or request fields from the CLI:

No analysis add-ons are enabled by default. Use to opt in, or to explicitly request no add-ons. Analysis add-ons and query fields apply only to OCR-supported inputs such as PDFs and images.

Available feature values are , , , , , and . The , , and features incur additional charges, as does the add-on, which is priced differently from the other add-ons. See the Document Intelligence add-on documentation and pricing for details.

More information about how to set up an Azure Document Intelligence Resource can be found here

Document Intelligence conversion in Python using an API key:

Omit to use when it is set, or otherwise.

Omit or set to request no analysis add-ons. When query fields are provided, MarkItDown automatically enables the required add-on. Models that return structured fields prepend them to the Markdown as YAML front matter. A single document uses a top-level mapping. When the service returns multiple documents, the front matter instead contains a list in service order, with a separate mapping for each document. Documents without extracted fields retain an empty mapping in that list; no front matter is emitted when all documents have empty fields. Selection groups are represented as lists of selected values.

To use Large Language Models for image descriptions (currently only for pptx and image files), provide and :

controls the OpenAI client's automatic retries for retryable errors (the default is 2); allows up to six attempts with backoff. See the OpenAI SDK retry documentation.

If any attempt succeeds, image conversion continues normally. If the client raises an error after exhausting its retries, or encounters a non-retryable error, MarkItDown tries other applicable converters and raises only if none succeeds.

Before starting significant work, please read What to Contribute, which describes what is in and out of scope for this repository.

This project welcomes contributions and suggestions. Most contributions require you to agree to a Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us the rights to use your contribution. For details, visit https://cla.opensource.microsoft.com.

When you submit a pull request, a CLA bot will automatically determine whether you need to provide a CLA and decorate the PR appropriately (e.g., status check, comment). Simply follow the instructions provided by the bot. You will only need to do this once across all repos using our CLA.

This project has adopted the Microsoft Open Source Code of Conduct. For more information see the Code of Conduct FAQ or contact opencode@microsoft.com with any additional questions or comments.

MarkItDown is a Python utility for converting files to Markdown for use with LLMs and related text analysis pipelines. This repository is intended to provide Python libraries that can be incorporated into other systems — not the end-user applications built on top of them.
• Improvements to the fidelity of existing converters (New formats are added sparingly -- especially if they incur new dependencies. In most cases, new formats can be better supported via 3rd-party plugins.)

We cannot accept additional applications, services, or servers. This includes:

Projects like these are genuinely useful, and we would rather see them thrive than be turned away. If you are interested in providing a web service, API, or graphical application for MarkItDown, please maintain it as a separate package or project that depends on from PyPI.

MarkItDown supports 3rd-party plugins, so support for a new format can be published and installed independently of this repository:

See to get started, and tag your repository so that others can find it.

You can help by looking at issues or helping review PRs. We have also marked some issues as 'open for contribution' and PRs as 'open for reviewing' to help facilitate community contributions. These labels are suggestions; contributions within the scope described above are welcome.
• Install in your environment and run tests: (Alternative) Use the Devcontainer which has all the dependencies installed: Reopen the project in Devcontainer and run: hatch

MarkItDown performs I/O with the privileges of the current process. Like or , it will access resources that the process itself can access.

Sanitize your inputs: Do not pass untrusted input directly to MarkItDown. If any part of the input may be controlled by an untrusted user or system, such as in hosted or server-side applications, it must be validated and restricted before calling MarkItDown. Depending on your environment, this may include restricting file paths, limiting URI schemes and network destinations, and blocking access to private, loopback, link-local, or metadata-service addresses.

Call only the conversion method you need: Prefer the narrowest conversion API that fits your use case. MarkItDown's method is intentionally permissive and can handle local files, remote URIs, and byte streams. If your application only needs to read local files, call instead. If you need more control over URI fetching, call yourself and pass the response object to . For maximum control, open a stream to the input you want converted and call .

Although MarkItDown enforces some resource limits, callers are responsible for configuring process or sandbox limits to protect against resource exhaustion.

Additionally, image captioning, speech transcription, Azure Document Intelligence, and Azure Content Understanding rely on web-hosted services to function. For local-only operations, install only the optional dependencies that you need and want to use.

This project may contain trademarks or logos for projects, products, or services. Authorized use of Microsoft trademarks or logos is subject to and must follow Microsoft's Trademark & Brand Guidelines. Use of Microsoft trademarks or logos in modified versions of this project must not cause confusion or imply Microsoft sponsorship. Any use of third-party trademarks or logos are subject to those third-party's policies.