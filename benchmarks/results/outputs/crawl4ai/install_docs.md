# [Installing uv](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#installing-uv)
## [Installation methods](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#installation-methods)
Install uv with our standalone installers or your package manager of choice.
### [Standalone installer](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#standalone-installer)
uv provides a standalone installer to download and install uv:
macOS and LinuxWindows
Use `curl` to download the script and execute it with `sh`:

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-0-1)$ curl -LsSf https://astral.sh/uv/install.sh | sh

```

If your system doesn't have `curl`, you can use `wget`:

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-1-1)$ wget -qO- https://astral.sh/uv/install.sh | sh

```

Request a specific version by including it in the URL:

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-2-1)$ curl -LsSf https://astral.sh/uv/0.13.15/install.sh | sh

```

Use `irm` to download the script and execute it with `iex`:

```
PS> powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

```

Changing the [execution policy](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies?view=powershell-7.4#powershell-execution-policies) allows running a script from the internet.
Request a specific version by including it in the URL:

```
PS> powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.13.15/install.ps1 | iex"

```

Tip
The installation script may be inspected before use:
macOS and LinuxWindows

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-5-1)$ curl -LsSf https://astral.sh/uv/install.sh | less

```


```
PS> powershell -c "irm https://astral.sh/uv/install.ps1 | more"

```

Alternatively, the installer or binaries can be downloaded directly from [GitHub](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#github-releases).
See the reference documentation on the [installer](file:///var/folders/rq/reference/installer/) for details on customizing your uv installation.
For convenience, uv is published to [PyPI](https://pypi.org/project/uv/).
If installing from PyPI, we recommend installing uv into an isolated environment, e.g., with `pipx`:

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-7-1)$ pipx install uv

```

However, `pip` can also be used:

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-8-1)$ pip install uv

```

Note
uv ships with prebuilt distributions (wheels) for many platforms; if a wheel is not available for a given platform, uv will be built from source, which requires a Rust toolchain. See the [contributing setup guide](https://github.com/astral-sh/uv/blob/main/CONTRIBUTING.md#setup) for details on building uv from source.
### [Homebrew](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#homebrew)
uv is available in the core Homebrew packages.

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-9-1)$ brew install uv

```

### [MacPorts](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#macports)
uv is available via [MacPorts](https://ports.macports.org/port/uv/).

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-10-1)$ sudo port install uv

```

uv is available via [WinGet](https://winstall.app/apps/astral-sh.uv).

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-11-1)$ winget install --id=astral-sh.uv  -e

```

uv is available via [Scoop](https://scoop.sh/#/apps?q=uv).

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-12-1)$ scoop install main/uv

```

uv provides a Docker image at [`ghcr.io/astral-sh/uv`](https://github.com/astral-sh/uv/pkgs/container/uv).
See our guide on [using uv in Docker](file:///var/folders/rq/guides/integration/docker/) for more details.
### [GitHub Releases](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#github-releases)
uv release artifacts can be downloaded directly from [GitHub Releases](https://github.com/astral-sh/uv/releases).
Each release page includes binaries for all supported platforms as well as instructions for using the standalone installer via `github.com` instead of `astral.sh`.
uv is available via [crates.io](https://crates.io).

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-13-1)$ cargo install --locked uv

```

Note
This method builds uv from source, which requires a compatible Rust toolchain.
## [Upgrading uv](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#upgrading-uv)
When uv is installed via the standalone installer, it can update itself on-demand:

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-14-1)$ uv self update

```

Tip
Updating uv will re-run the installer and can modify your shell profiles. To disable this behavior, set `UV_NO_MODIFY_PATH=1`.
When another installation method is used, self-updates are disabled. Use the package manager's upgrade method instead. For example, with `pip`:

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-15-1)$ pip install --upgrade uv

```

## [Shell autocompletion](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#shell-autocompletion)
Tip
You can run `echo $SHELL` to help you determine your shell.
To enable shell autocompletion for uv commands, run one of the following:
BashZshfishElvishPowerShell / pwsh

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-16-1)echo 'eval "$(uv generate-shell-completion bash)"' >> ~/.bashrc

```


```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-17-1)echo 'eval "$(uv generate-shell-completion zsh)"' >> ~/.zshrc

```


```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-18-1)echo 'uv generate-shell-completion fish | source' > ~/.config/fish/completions/uv.fish

```


```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-19-1)echo 'eval (uv generate-shell-completion elvish | slurp)' >> ~/.elvish/rc.elv

```


```
if (!(Test-Path -Path $PROFILE)) {
  New-Item -ItemType File -Path $PROFILE -Force
}
Add-Content -Path $PROFILE -Value '(& uv generate-shell-completion powershell) | Out-String | Invoke-Expression'

```

To enable shell autocompletion for uvx, run one of the following:
BashZshfishElvishPowerShell / pwsh

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-21-1)echo 'eval "$(uvx --generate-shell-completion bash)"' >> ~/.bashrc

```


```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-22-1)echo 'eval "$(uvx --generate-shell-completion zsh)"' >> ~/.zshrc

```


```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-23-1)echo 'uvx --generate-shell-completion fish | source' > ~/.config/fish/completions/uvx.fish

```


```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-24-1)echo 'eval (uvx --generate-shell-completion elvish | slurp)' >> ~/.elvish/rc.elv

```


```
if (!(Test-Path -Path $PROFILE)) {
  New-Item -ItemType File -Path $PROFILE -Force
}
Add-Content -Path $PROFILE -Value '(& uvx --generate-shell-completion powershell) | Out-String | Invoke-Expression'

```

Then restart the shell or source the shell config file.
## [Uninstallation](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#uninstallation)
If you need to remove uv from your system, follow these steps:
  1. Clean up stored data (optional):

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-26-1)$ uv cache clean
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-26-2)$ rm -r "$(uv python dir)"
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-26-3)$ rm -r "$(uv tool dir)"

```

Tip
Before removing the binaries, you may want to remove any data that uv has stored. See the [storage reference](file:///var/folders/rq/reference/storage/) for details on where uv stores data.
  2. Remove the uv, uvx, and uvw binaries:
macOS and LinuxWindows

```
[](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#__codelineno-27-1)$ rm ~/.local/bin/uv ~/.local/bin/uvx

```


```
PS> rm $HOME\.local\bin\uv.exe
PS> rm $HOME\.local\bin\uvx.exe
PS> rm $HOME\.local\bin\uvw.exe

```

Note
Prior to 0.5.0, uv was installed into `~/.cargo/bin`. The binaries can be removed from there to uninstall. Upgrading from an older version will not automatically remove the binaries from `~/.cargo/bin`.


## [Next steps](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/T/c4a_f43c6325a903ef7520f46b00263bc7c6.html#next-steps)
See the [first steps](file:///var/folders/rq/mhz4l4514f1g8x6xbl2vjc8w0000gn/first-steps/) or jump straight to the [guides](file:///var/folders/rq/guides/) to start using uv.
Back to top 
