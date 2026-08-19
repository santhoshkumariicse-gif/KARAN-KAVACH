$replacements = @(
    @("KAVACH-X", "KARAN-KAVACH"),
    @("kavach-x", "karan-kavach"),
    @("apps.dashboard", "apps.command_console"),
    @("core.patching", "core.remediation"),
    @("core.reasoner", "core.reasoning"),
    @("core.security", "security"),
    @("core.regression.proof", "core.assurance.engine"),
    @("ProofEngine", "AssuranceEngine"),
    @("PatchEngine", "RemediationEngine"),
    @("PatchContextBuilder", "RemediationContextBuilder"),
    @("PatchAgent", "RemediationAgent"),
    @("ProofResult", "AssuranceResult"),
    @("PatchStatus", "RemediationStatus"),
    @("PatchArtifact", "RemediationArtifact"),
    @("PatchDecision", "RemediationDecision"),
    @("ProofRejection", "AssuranceRejection")
)

$files = Get-ChildItem -Path . -Recurse -Include *.py, *.html, *.css, *.md, *.toml, *.json -Exclude "venv\*" | Where-Object { $_.FullName -notmatch "\\venv\\" }

foreach ($file in $files) {
    $content = Get-Content $file.FullName -Raw
    $modified = $false
    foreach ($pair in $replacements) {
        $key = $pair[0]
        $val = $pair[1]
        if ($content -cmatch [regex]::Escape($key)) {
            $content = $content -creplace [regex]::Escape($key), $val
            $modified = $true
        }
    }
    if ($modified) {
        Set-Content -Path $file.FullName -Value $content -NoNewline
        Write-Output "Updated: $($file.FullName)"
    }
}
