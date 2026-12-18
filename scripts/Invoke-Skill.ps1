<#
.SYNOPSIS
PowerShell runner for standalone skill repository api-pagination-cursor-keyset.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/api-pagination-cursor-keyset'
)

$ErrorActionPreference = 'Stop'
$SkillId = '033'
$SkillSlug = 'api-pagination-cursor-keyset'
$RepoUrl = 'https://github.com/vbc-official/api-pagination-cursor-keyset.git'

$RequiredInputs = @(
    @{ Field = 'Sort Order & Filters'; Detail = 'Primary sort column(s), direction (ASC/DESC), and filter parameters.' },
    @{ Field = 'Database & Indexes'; Detail = 'SQL engine (PostgreSQL/MySQL) and existing composite indexes.' },
    @{ Field = 'API Style'; Detail = 'REST (data, next_cursor, has_more) or GraphQL Relay (edges, pageInfo).' },
    @{ Field = 'UI Requirements'; Detail = 'Infinite scroll / Next-Prev buttons vs arbitrary page-number jumping.' }
)
$Checklist = @(
    'Composite index migration matching exact ORDER BY tuple.',
    'Cursor encode/decode helper with strict input validation.',
    'Query implementation using LIMIT + 1 without OFFSET.',
    'EXPLAIN ANALYZE verification and concurrent-write pagination test.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Scalable Cursor and Keyset Pagination vs Offset Pitfalls'
            Category = 'Backend & API Architecture'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
