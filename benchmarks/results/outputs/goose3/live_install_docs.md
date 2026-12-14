Installation | uv

Install uv with our standalone installers or your package manager of choice.

uv provides a standalone installer to download and install uv:

Use to download the script and execute it with : If your system doesn't have , you can use : Request a specific version by including it in the URL: Use to download the script and execute it with : Changing the execution policy allows running a script from the internet. Request a specific version by including it in the URL:

See the reference documentation on the installer for details on customizing your uv installation.

For convenience, uv is published to PyPI.

If installing from PyPI, we recommend installing uv into an isolated environment, e.g., with :

However, can also be used:

uv ships with prebuilt distributions (wheels) for many platforms; if a wheel is not available for a given platform, uv will be built from source, which requires a Rust toolchain. See the contributing setup guide for details on building uv from source.

uv is available in the core Homebrew packages.

uv is available via MacPorts.

uv is available via WinGet.

uv is available via Scoop.

See our guide on using uv in Docker for more details.

uv release artifacts can be downloaded directly from GitHub Releases.

Each release page includes binaries for all supported platforms as well as instructions for using the standalone installer via instead of .

uv is available via crates.io.

When uv is installed via the standalone installer, it can update itself on-demand:

When another installation method is used, self-updates are disabled. Use the package manager's upgrade method instead. For example, with :

To enable shell autocompletion for uv commands, run one of the following:

To enable shell autocompletion for uvx, run one of the following:

Then restart the shell or source the shell config file.

If you need to remove uv from your system, follow these steps:
• Before removing the binaries, you may want to remove any data that uv has stored. See the storage reference for details on where uv stores data.
• Prior to 0.5.0, uv was installed into . The binaries can be removed from there to uninstall. Upgrading from an older version will not automatically remove the binaries from .

See the first steps or jump straight to the guides to start using uv.