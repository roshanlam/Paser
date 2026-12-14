Installation

Installing uv

Installation methods

Install uv with our standalone installers or your package manager of choice.

Standalone installer

uv provides a standalone installer to download and install uv:

See the reference documentation on the installer for details on customizing your uv installation.

PyPI

For convenience, uv is published to PyPI.

If installing from PyPI, we recommend installing uv into an isolated environment, e.g., with pipx:

However, pip can also be used:

Homebrew

uv is available in the core Homebrew packages.

MacPorts

uv is available via MacPorts.

WinGet

uv is available via WinGet.

Scoop

uv is available via Scoop.

Docker

uv provides a Docker image at ghcr.io/astral-sh/uv.

See our guide on using uv in Docker for more details.

GitHub Releases

uv release artifacts can be downloaded directly from GitHub Releases.

Each release page includes binaries for all supported platforms as well as instructions for using the standalone installer via github.com instead of astral.sh.

Cargo

uv is available via crates.io.

Note

This method builds uv from source, which requires a compatible Rust toolchain.

Upgrading uv

When uv is installed via the standalone installer, it can update itself on-demand:

When another installation method is used, self-updates are disabled. Use the package manager's upgrade method instead. For example, with pip:

Shell autocompletion

To enable shell autocompletion for uv commands, run one of the following:

To enable shell autocompletion for uvx, run one of the following:

Then restart the shell or source the shell config file.

Uninstallation

If you need to remove uv from your system, follow these steps:

Clean up stored data (optional):

$ uv cache clean $ rm -r"$(uv python dir)" $ rm -r"$(uv tool dir)"

Tip

Before removing the binaries, you may want to remove any data that uv has stored. See the storage reference for details on where uv stores data.

Remove the uv, uvx, and uvw binaries:

macOS and LinuxWindows

$ rm ~/.local/bin/uv ~/.local/bin/uvx

PS> rm $HOME\.local\bin\uv.exe PS> rm $HOME\.local\bin\uvx.exe PS> rm $HOME\.local\bin\uvw.exe

Note

Prior to 0.5.0, uv was installed into ~/.cargo/bin. The binaries can be removed from there to uninstall. Upgrading from an older version will not automatically remove the binaries from ~/.cargo/bin.

Next steps