Title: Installation | uv

URL Source: https://docs.astral.sh/uv/getting-started/installation/

Markdown Content:
- [x] - [x] 

[Skip to content](https://docs.astral.sh/uv/getting-started/installation/#installing-uv)

[![Image 1: logo](https://docs.astral.sh/uv/assets/logo-letter.svg)](https://docs.astral.sh/uv/ "uv")

 uv 

 Installation 

 Initializing search 

[uv](https://github.com/astral-sh/uv "Go to repository")

[![Image 2: logo](https://docs.astral.sh/uv/assets/logo-letter.svg)](https://docs.astral.sh/uv/ "uv") uv  

[uv](https://github.com/astral-sh/uv "Go to repository")

*   [Introduction](https://docs.astral.sh/uv/)
*   - [x] [Getting started](https://docs.astral.sh/uv/getting-started/)  Getting started  
    *   - [x]  Installation  [Installation](https://docs.astral.sh/uv/getting-started/installation/) Table of contents  
        *   [Installation methods](https://docs.astral.sh/uv/getting-started/installation/#installation-methods)
            *   [Standalone installer](https://docs.astral.sh/uv/getting-started/installation/#standalone-installer)
            *   [PyPI](https://docs.astral.sh/uv/getting-started/installation/#pypi)
            *   [Homebrew](https://docs.astral.sh/uv/getting-started/installation/#homebrew)
            *   [MacPorts](https://docs.astral.sh/uv/getting-started/installation/#macports)
            *   [WinGet](https://docs.astral.sh/uv/getting-started/installation/#winget)
            *   [Scoop](https://docs.astral.sh/uv/getting-started/installation/#scoop)
            *   [Docker](https://docs.astral.sh/uv/getting-started/installation/#docker)
            *   [GitHub Releases](https://docs.astral.sh/uv/getting-started/installation/#github-releases)
            *   [Cargo](https://docs.astral.sh/uv/getting-started/installation/#cargo)

        *   [Upgrading uv](https://docs.astral.sh/uv/getting-started/installation/#upgrading-uv)
        *   [Shell autocompletion](https://docs.astral.sh/uv/getting-started/installation/#shell-autocompletion)
        *   [Uninstallation](https://docs.astral.sh/uv/getting-started/installation/#uninstallation)
        *   [Next steps](https://docs.astral.sh/uv/getting-started/installation/#next-steps)

    *   [First steps](https://docs.astral.sh/uv/getting-started/first-steps/)
    *   [Features](https://docs.astral.sh/uv/getting-started/features/)
    *   [Getting help](https://docs.astral.sh/uv/getting-started/help/)

*   - [x] [Guides](https://docs.astral.sh/uv/guides/)  Guides  
    *   [Installing Python](https://docs.astral.sh/uv/guides/install-python/)
    *   [Running scripts](https://docs.astral.sh/uv/guides/scripts/)
    *   [Using tools](https://docs.astral.sh/uv/guides/tools/)
    *   [Working on projects](https://docs.astral.sh/uv/guides/projects/)
    *   [Publishing packages](https://docs.astral.sh/uv/guides/package/)
    *   - [x] [Migration](https://docs.astral.sh/uv/guides/migration/)  Migration  
        *   [From pip to a uv project](https://docs.astral.sh/uv/guides/migration/pip-to-project/)

    *   - [x] [Integrations](https://docs.astral.sh/uv/guides/integration/)  Integrations  
        *   [Docker](https://docs.astral.sh/uv/guides/integration/docker/)
        *   [Jupyter](https://docs.astral.sh/uv/guides/integration/jupyter/)
        *   [marimo](https://docs.astral.sh/uv/guides/integration/marimo/)
        *   [GitHub Actions](https://docs.astral.sh/uv/guides/integration/github/)
        *   [GitLab CI/CD](https://docs.astral.sh/uv/guides/integration/gitlab/)
        *   [Pre-commit](https://docs.astral.sh/uv/guides/integration/pre-commit/)
        *   [PyTorch](https://docs.astral.sh/uv/guides/integration/pytorch/)
        *   [FastAPI](https://docs.astral.sh/uv/guides/integration/fastapi/)
        *   [Bazel](https://docs.astral.sh/uv/guides/integration/bazel/)
        *   [Azure Artifacts](https://docs.astral.sh/uv/guides/integration/azure/)
        *   [Google Artifact Registry](https://docs.astral.sh/uv/guides/integration/google/)
        *   [AWS CodeArtifact](https://docs.astral.sh/uv/guides/integration/aws/)
        *   [JFrog Artifactory](https://docs.astral.sh/uv/guides/integration/jfrog/)
        *   [Renovate](https://docs.astral.sh/uv/guides/integration/renovate/)
        *   [Dependabot](https://docs.astral.sh/uv/guides/integration/dependabot/)
        *   [AWS Lambda](https://docs.astral.sh/uv/guides/integration/aws-lambda/)
        *   [Coiled](https://docs.astral.sh/uv/guides/integration/coiled/)

*   - [x] [Concepts](https://docs.astral.sh/uv/concepts/)  Concepts  
    *   - [x] [Projects](https://docs.astral.sh/uv/concepts/projects/)  Projects  
        *   [Structure and files](https://docs.astral.sh/uv/concepts/projects/layout/)
        *   [Creating projects](https://docs.astral.sh/uv/concepts/projects/init/)
        *   [Managing dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/)
        *   [Running commands](https://docs.astral.sh/uv/concepts/projects/run/)
        *   [Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)
        *   [Configuring projects](https://docs.astral.sh/uv/concepts/projects/config/)
        *   [Building distributions](https://docs.astral.sh/uv/concepts/projects/build/)
        *   [Exporting lockfiles](https://docs.astral.sh/uv/concepts/projects/export/)
        *   [Using workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/)

    *   [Tools](https://docs.astral.sh/uv/concepts/tools/)
    *   [Python versions](https://docs.astral.sh/uv/concepts/python-versions/)
    *   [Configuration files](https://docs.astral.sh/uv/concepts/configuration-files/)
    *   [Package indexes](https://docs.astral.sh/uv/concepts/indexes/)
    *   [Resolution](https://docs.astral.sh/uv/concepts/resolution/)
    *   [Build backend](https://docs.astral.sh/uv/concepts/build-backend/)
    *   - [x] [Authentication](https://docs.astral.sh/uv/concepts/authentication/)  Authentication  
        *   [The auth CLI](https://docs.astral.sh/uv/concepts/authentication/cli/)
        *   [HTTP credentials](https://docs.astral.sh/uv/concepts/authentication/http/)
        *   [Git credentials](https://docs.astral.sh/uv/concepts/authentication/git/)
        *   [TLS certificates](https://docs.astral.sh/uv/concepts/authentication/certificates/)
        *   [Third-party services](https://docs.astral.sh/uv/concepts/authentication/third-party/)

    *   [Caching](https://docs.astral.sh/uv/concepts/cache/)
    *   [Preview features](https://docs.astral.sh/uv/concepts/preview/)
    *   - [x] [The pip interface](https://docs.astral.sh/uv/pip/)  The pip interface  
        *   [Using environments](https://docs.astral.sh/uv/pip/environments/)
        *   [Managing packages](https://docs.astral.sh/uv/pip/packages/)
        *   [Inspecting environments](https://docs.astral.sh/uv/pip/inspection/)
        *   [Declaring dependencies](https://docs.astral.sh/uv/pip/dependencies/)
        *   [Locking environments](https://docs.astral.sh/uv/pip/compile/)
        *   [Compatibility with pip](https://docs.astral.sh/uv/pip/compatibility/)

*   - [x] [Reference](https://docs.astral.sh/uv/reference/)  Reference  
    *   [Commands](https://docs.astral.sh/uv/reference/cli/)
    *   [Settings](https://docs.astral.sh/uv/reference/settings/)
    *   [Environment variables](https://docs.astral.sh/uv/reference/environment/)
    *   [Storage](https://docs.astral.sh/uv/reference/storage/)
    *   [Installer options](https://docs.astral.sh/uv/reference/installer/)
    *   - [x] [Troubleshooting](https://docs.astral.sh/uv/reference/troubleshooting/)  Troubleshooting  
        *   [Build failures](https://docs.astral.sh/uv/reference/troubleshooting/build-failures/)
        *   [Reproducible examples](https://docs.astral.sh/uv/reference/troubleshooting/reproducible-examples/)

    *   [Contributing](https://docs.astral.sh/uv/reference/contributing/)
    *   - [x] [Internals](https://docs.astral.sh/uv/reference/internals/)  Internals  
        *   [Resolver](https://docs.astral.sh/uv/reference/internals/resolver/)
        *   [Workspace Metadata](https://docs.astral.sh/uv/reference/internals/metadata/)

    *   [Benchmarks](https://docs.astral.sh/uv/reference/benchmarks/)
    *   - [x] [Policies](https://docs.astral.sh/uv/reference/policies/)  Policies  
        *   [Versioning](https://docs.astral.sh/uv/reference/policies/versioning/)
        *   [Platform support](https://docs.astral.sh/uv/reference/policies/platforms/)
        *   [Python support](https://docs.astral.sh/uv/reference/policies/python/)
        *   [Rust support](https://docs.astral.sh/uv/reference/policies/rust/)
        *   [License](https://docs.astral.sh/uv/reference/policies/license/)

 Table of contents  
*   [Installation methods](https://docs.astral.sh/uv/getting-started/installation/#installation-methods)
    *   [Standalone installer](https://docs.astral.sh/uv/getting-started/installation/#standalone-installer)
    *   [PyPI](https://docs.astral.sh/uv/getting-started/installation/#pypi)
    *   [Homebrew](https://docs.astral.sh/uv/getting-started/installation/#homebrew)
    *   [MacPorts](https://docs.astral.sh/uv/getting-started/installation/#macports)
    *   [WinGet](https://docs.astral.sh/uv/getting-started/installation/#winget)
    *   [Scoop](https://docs.astral.sh/uv/getting-started/installation/#scoop)
    *   [Docker](https://docs.astral.sh/uv/getting-started/installation/#docker)
    *   [GitHub Releases](https://docs.astral.sh/uv/getting-started/installation/#github-releases)
    *   [Cargo](https://docs.astral.sh/uv/getting-started/installation/#cargo)

*   [Upgrading uv](https://docs.astral.sh/uv/getting-started/installation/#upgrading-uv)
*   [Shell autocompletion](https://docs.astral.sh/uv/getting-started/installation/#shell-autocompletion)
*   [Uninstallation](https://docs.astral.sh/uv/getting-started/installation/#uninstallation)
*   [Next steps](https://docs.astral.sh/uv/getting-started/installation/#next-steps)

1.   [Introduction](https://docs.astral.sh/uv/)
2.   [Getting started](https://docs.astral.sh/uv/getting-started/)

# [Installing uv](https://docs.astral.sh/uv/getting-started/installation/#installing-uv)

## [Installation methods](https://docs.astral.sh/uv/getting-started/installation/#installation-methods)

Install uv with our standalone installers or your package manager of choice.

### [Standalone installer](https://docs.astral.sh/uv/getting-started/installation/#standalone-installer)

uv provides a standalone installer to download and install uv:

macOS and Linux Windows 

Use `curl` to download the script and execute it with `sh`:

```
$ curl -LsSf https://astral.sh/uv/install.sh | sh
```

If your system doesn't have `curl`, you can use `wget`:

```
$ wget -qO- https://astral.sh/uv/install.sh | sh
```

Request a specific version by including it in the URL:

```
$ curl -LsSf https://astral.sh/uv/0.13.15/install.sh | sh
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

macOS and Linux Windows 

```
$ curl -LsSf https://astral.sh/uv/install.sh | less
```

```
PS> powershell -c "irm https://astral.sh/uv/install.ps1 | more"
```

Alternatively, the installer or binaries can be downloaded directly from [GitHub](https://docs.astral.sh/uv/getting-started/installation/#github-releases).

See the reference documentation on the [installer](https://docs.astral.sh/uv/reference/installer/) for details on customizing your uv installation.

### [PyPI](https://docs.astral.sh/uv/getting-started/installation/#pypi)

For convenience, uv is published to [PyPI](https://pypi.org/project/uv/).

If installing from PyPI, we recommend installing uv into an isolated environment, e.g., with `pipx`:

```
$ pipx install uv
```

However, `pip` can also be used:

```
$ pip install uv
```

Note

uv ships with prebuilt distributions (wheels) for many platforms; if a wheel is not available for a given platform, uv will be built from source, which requires a Rust toolchain. See the [contributing setup guide](https://github.com/astral-sh/uv/blob/main/CONTRIBUTING.md#setup) for details on building uv from source.

### [Homebrew](https://docs.astral.sh/uv/getting-started/installation/#homebrew)

uv is available in the core Homebrew packages.

```
$ brew install uv
```

### [MacPorts](https://docs.astral.sh/uv/getting-started/installation/#macports)

uv is available via [MacPorts](https://ports.macports.org/port/uv/).

```
$ sudo port install uv
```

### [WinGet](https://docs.astral.sh/uv/getting-started/installation/#winget)

uv is available via [WinGet](https://winstall.app/apps/astral-sh.uv).

```
$ winget install --id=astral-sh.uv  -e
```

### [Scoop](https://docs.astral.sh/uv/getting-started/installation/#scoop)

uv is available via [Scoop](https://scoop.sh/#/apps?q=uv).

```
$ scoop install main/uv
```

### [Docker](https://docs.astral.sh/uv/getting-started/installation/#docker)

uv provides a Docker image at [`ghcr.io/astral-sh/uv`](https://github.com/astral-sh/uv/pkgs/container/uv).

See our guide on [using uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/) for more details.

### [GitHub Releases](https://docs.astral.sh/uv/getting-started/installation/#github-releases)

uv release artifacts can be downloaded directly from [GitHub Releases](https://github.com/astral-sh/uv/releases).

Each release page includes binaries for all supported platforms as well as instructions for using the standalone installer via `github.com` instead of `astral.sh`.

### [Cargo](https://docs.astral.sh/uv/getting-started/installation/#cargo)

uv is available via [crates.io](https://crates.io/).

```
$ cargo install --locked uv
```

Note

This method builds uv from source, which requires a compatible Rust toolchain.

## [Upgrading uv](https://docs.astral.sh/uv/getting-started/installation/#upgrading-uv)

When uv is installed via the standalone installer, it can update itself on-demand:

```
$ uv self update
```

Tip

Updating uv will re-run the installer and can modify your shell profiles. To disable this behavior, set `UV_NO_MODIFY_PATH=1`.

When another installation method is used, self-updates are disabled. Use the package manager's upgrade method instead. For example, with `pip`:

```
$ pip install --upgrade uv
```

## [Shell autocompletion](https://docs.astral.sh/uv/getting-started/installation/#shell-autocompletion)

Tip

You can run `echo $SHELL` to help you determine your shell.

To enable shell autocompletion for uv commands, run one of the following:

Bash Zsh fish Elvish PowerShell / pwsh 

```
echo 'eval "$(uv generate-shell-completion bash)"' >> ~/.bashrc
```

```
echo 'eval "$(uv generate-shell-completion zsh)"' >> ~/.zshrc
```

```
echo 'uv generate-shell-completion fish | source' > ~/.config/fish/completions/uv.fish
```

```
echo 'eval (uv generate-shell-completion elvish | slurp)' >> ~/.elvish/rc.elv
```

```
if (!(Test-Path -Path $PROFILE)) {
  New-Item -ItemType File -Path $PROFILE -Force
}
Add-Content -Path $PROFILE -Value '(& uv generate-shell-completion powershell) | Out-String | Invoke-Expression'
```

To enable shell autocompletion for uvx, run one of the following:

Bash Zsh fish Elvish PowerShell / pwsh 

```
echo 'eval "$(uvx --generate-shell-completion bash)"' >> ~/.bashrc
```

```
echo 'eval "$(uvx --generate-shell-completion zsh)"' >> ~/.zshrc
```

```
echo 'uvx --generate-shell-completion fish | source' > ~/.config/fish/completions/uvx.fish
```

```
echo 'eval (uvx --generate-shell-completion elvish | slurp)' >> ~/.elvish/rc.elv
```

```
if (!(Test-Path -Path $PROFILE)) {
  New-Item -ItemType File -Path $PROFILE -Force
}
Add-Content -Path $PROFILE -Value '(& uvx --generate-shell-completion powershell) | Out-String | Invoke-Expression'
```

Then restart the shell or source the shell config file.

## [Uninstallation](https://docs.astral.sh/uv/getting-started/installation/#uninstallation)

If you need to remove uv from your system, follow these steps:

1.   Clean up stored data (optional):

```
$ uv cache clean
$ rm -r "$(uv python dir)"
$ rm -r "$(uv tool dir)"
``` Tip

Before removing the binaries, you may want to remove any data that uv has stored. See the [storage reference](https://docs.astral.sh/uv/reference/storage/) for details on where uv stores data. 
2.   Remove the uv, uvx, and uvw binaries:

macOS and Linux Windows  ```
$ rm ~/.local/bin/uv ~/.local/bin/uvx
```  ```
PS> rm $HOME\.local\bin\uv.exe
PS> rm $HOME\.local\bin\uvx.exe
PS> rm $HOME\.local\bin\uvw.exe
```    Note

Prior to 0.5.0, uv was installed into `~/.cargo/bin`. The binaries can be removed from there to uninstall. Upgrading from an older version will not automatically remove the binaries from `~/.cargo/bin`. 

## [Next steps](https://docs.astral.sh/uv/getting-started/installation/#next-steps)

See the [first steps](https://docs.astral.sh/uv/getting-started/first-steps/) or jump straight to the [guides](https://docs.astral.sh/uv/guides/) to start using uv.

December 12, 2026

 Back to top [Previous Getting started](https://docs.astral.sh/uv/getting-started/)[Next First steps](https://docs.astral.sh/uv/getting-started/first-steps/)

 Made with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)

[](https://github.com/astral-sh/uv "github.com")[](https://discord.com/invite/astral-sh "discord.com")[](https://pypi.org/project/uv/ "pypi.org")[](https://x.com/astral_sh "x.com")
