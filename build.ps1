<#
.SYNOPSIS
Installs the kit's sandbox toolchain recipe, rocky9-systemd-<version>.json,
outside the kit (README.md, Operators: Windows (Podman Machine)).

.DESCRIPTION
Nothing is built: the recipe pins the Rocky Linux 9 init image by digest, and
the sandbox's --container-toolchain add pulls it. The script copies the kit's
rocky9-systemd.json, byte for byte, to the recipe directory; it needs neither
podman.exe nor a running Podman machine. The sandbox reaches Windows files
through drive letters only (C:\ is /mnt/c), so the kit and the recipe
directory must be on a drive letter. The script never changes the sandbox
toolchain library: it prints the commands that register the recipe.

.PARAMETER RecipeDir
Where to write rocky9-systemd-<version>.json
(default: %LOCALAPPDATA%\rocky9-systemd-toolchain).
#>
[CmdletBinding()]
param(
    [string]$RecipeDir = ''
)

Set-StrictMode -Version 3
$ErrorActionPreference = 'Stop'

$Name = 'rocky9-systemd'
$Wrappers = 'sandbox-container, claude-container, codex-container, opencode-container, pi-container or antigravity-container'

function Exit-Build([string]$Message) {
    [Console]::Error.WriteLine('build.ps1: ' + $Message)
    exit 1
}

function Get-FullPath([string]$Path) {
    return [IO.Path]::GetFullPath($Path).TrimEnd([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar)
}

function Test-Inside([string]$Path, [string]$Directory) {
    $comparison = [StringComparison]::OrdinalIgnoreCase
    if ([IO.Path]::DirectorySeparatorChar -eq '/') { $comparison = [StringComparison]::Ordinal }
    if ([string]::Equals($Path, $Directory, $comparison)) { return $true }
    foreach ($separator in @([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar)) {
        if ($Path.StartsWith($Directory + $separator, $comparison)) { return $true }
    }
    return $false
}

function Test-SandboxPath([string]$Path) {
    # Whether the sandbox's Windows entry can translate the full path: a drive
    # letter (C:\Kits is /mnt/c/Kits), or an absolute POSIX path, as PowerShell
    # 7 gives on Linux. \\server\share and \\?\C:\ are not translated.
    return ($Path -match '^[A-Za-z]:(?:[\\/]|\z)') -or ($Path -match '^/(?!/)')
}

function Get-RecipeField($Recipe, [string]$Field) {
    # The value of a top-level field of the parsed recipe, or $null.
    if ($Recipe -isnot [Management.Automation.PSCustomObject]) { return $null }
    $property = $Recipe.PSObject.Properties[$Field]
    if ($null -eq $property) { return $null }
    return $property.Value
}

$kit = Get-FullPath $PSScriptRoot
if (-not (Test-SandboxPath $kit)) {
    Exit-Build ('the kit ' + $kit + ' is not on a drive letter; the sandbox reaches Windows files only through ' +
        'drive letters, so copy the kit to a local drive')
}

# The recipe must stay outside the kit: the sandbox refuses a recipe inside a
# session's writable mounts, and the kit must not become a workspace.
if (-not $RecipeDir) {
    if (-not $env:LOCALAPPDATA) { Exit-Build 'LOCALAPPDATA is not set; pass -RecipeDir' }
    $RecipeDir = Join-Path $env:LOCALAPPDATA 'rocky9-systemd-toolchain'
}
# A relative -RecipeDir is relative to the PowerShell location, not to the process's directory.
try {
    $RecipeDir = Get-FullPath ($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($RecipeDir))
} catch {
    Exit-Build ('cannot use the recipe directory ' + $RecipeDir + ': ' + $_.Exception.Message +
        '; choose a directory on a local drive (-RecipeDir)')
}
if (Test-Inside $RecipeDir $kit) {
    Exit-Build ('the recipe directory ' + $RecipeDir + ' is inside the kit; the sandbox refuses recipes inside a ' +
        "session's writable mounts, so choose a directory outside it (-RecipeDir)")
}
if (-not (Test-SandboxPath $RecipeDir)) {
    Exit-Build ('the recipe directory ' + $RecipeDir + ' is not on a drive letter; the sandbox reaches Windows ' +
        'files only through drive letters, so choose a directory on a local drive (-RecipeDir)')
}

# The installed file is named after the recipe's own name and version.
$sourceRecipe = Join-Path $kit ($Name + '.json')
if (-not (Test-Path -LiteralPath $sourceRecipe -PathType Leaf)) { Exit-Build ('cannot read the kit''s recipe ' + $sourceRecipe) }
try {
    $parsed = [IO.File]::ReadAllText($sourceRecipe) | ConvertFrom-Json
} catch {
    Exit-Build ('cannot read ' + $sourceRecipe + ': ' + $_.Exception.Message)
}
$recipeName = Get-RecipeField $parsed 'name'
if (-not (($recipeName -is [string]) -and ($recipeName -ceq $Name))) {
    Exit-Build ($sourceRecipe + ' does not name the toolchain ' + $Name)
}
$version = Get-RecipeField $parsed 'version'
if (-not (($version -is [string]) -and ($version -cmatch '^[0-9A-Za-z][0-9A-Za-z._-]*\z'))) {
    Exit-Build ($sourceRecipe + ' has no usable version: ' + [string]$version)
}
$recipe = Join-Path $RecipeDir ($Name + '-' + $version + '.json')

# The wrappers' --container-toolchain add refuses a recipe inside the directory
# it runs from, or inside that directory's parent when setup saved the worktree
# scope. The recipe is never inside the kit, so the kit is accepted unless its
# parent contains the recipe, as with a kit cloned directly in the home
# directory; the kit's tests directory, whose parent is the kit, is accepted
# in every case.
$registerDir = $kit
$kitParent = [IO.Path]::GetDirectoryName($kit)
if ($kitParent) { $kitParent = Get-FullPath $kitParent }
if (-not $kitParent -or (Test-Inside $recipe $kitParent)) {
    $registerDir = Join-Path $kit 'tests'
    if (-not (Test-Path -LiteralPath $registerDir -PathType Container)) {
        Exit-Build ('the kit has no tests directory (' + $registerDir + '); clone the kit again')
    }
}

# Copy to a temporary file next to the recipe, then replace the recipe in one step.
$staged = Join-Path $RecipeDir ('.' + $Name + '-' + $version + '.' + [Guid]::NewGuid().ToString('N') + '.tmp')
try {
    [void][IO.Directory]::CreateDirectory($RecipeDir)
    [IO.File]::Copy($sourceRecipe, $staged)
    if ([IO.File]::Exists($recipe)) {
        # [NullString]::Value: a plain $null would reach .NET as an empty backup path.
        [IO.File]::Replace($staged, $recipe, [NullString]::Value)
    } else {
        [IO.File]::Move($staged, $recipe)
    }
} catch {
    $reason = $_.Exception.Message
    Remove-Item -LiteralPath $staged -Force -ErrorAction SilentlyContinue
    Exit-Build ('cannot write ' + $recipe + ': ' + $reason)
}

Write-Output ''
Write-Output ('Installed the ' + $Name + ' ' + $version + ' recipe (nothing to build: it pins the image by digest).')
Write-Output ('Recipe: ' + $recipe)
Write-Output ''
Write-Output ('Register the toolchain from PowerShell with any sandbox wrapper (' + $Wrappers + '), for example:')
Write-Output ''
Write-Output ('  Set-Location -LiteralPath ''' + $registerDir.Replace("'", "''") + '''')
Write-Output ('  sandbox-container --container-toolchain add ''' + $recipe.Replace("'", "''") + '''')
Write-Output ''
Write-Output 'Run them as printed, not from your home directory: the wrappers refuse a recipe inside the directory they run from.'
Write-Output 'Close running sessions that have a container engine before replacing an installed version.'
