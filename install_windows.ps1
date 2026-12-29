param(
    [switch]$Ping,
    [string]$Workspace = ""
)
$ErrorActionPreference = "Stop"
$ArgsList = @("-X", "utf8", "$PSScriptRoot\install.py")
if ($Ping) { $ArgsList += "--ping" }
if ($Workspace) { $ArgsList += @("--workspace", $Workspace) }
python @ArgsList
exit $LASTEXITCODE
