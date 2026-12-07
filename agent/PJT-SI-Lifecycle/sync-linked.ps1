# 원본 리포(Dykim-Agents-Skills)의 스킬 7종(requirements-generator · flowchart-defense · ia-builder · qa-master · meeting-minutes · weekly-report · wbs-generator)과
# 하네스 2종(screen-spec-id · test-runner)을 이 리포의 사본으로 다시 가져온다.
# 사용: ./sync-linked.ps1 [-Source <원본 리포 경로>]      (기본: ..\.. = 이 폴더가 든 원본 리포)
# 사본 폴더를 비우고 원본의 추적 파일로 다시 채운다. 사본을 직접 고친 내용은 사라진다 (LINKED.md).
param([string]$Source = (Join-Path $PSScriptRoot '..\..'))
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
if (-not (Test-Path (Join-Path $Source '.git'))) { throw "원본 리포 미발견: $Source" }

function Copy-Linked([string]$From, [string]$To) {
    $dst = Join-Path $PSScriptRoot $To
    if (Test-Path $dst) { Remove-Item -Recurse -Force -Confirm:$false $dst }
    New-Item -ItemType Directory -Force $dst | Out-Null
    $files = @(& git -C $Source -c core.quotepath=false ls-files -- $From)
    if ($files.Count -eq 0) { throw "원본에 파일 0건: $From" }
    foreach ($f in $files) {
        $rel = $f.Substring($From.Length + 1)
        $target = Join-Path $dst $rel
        New-Item -ItemType Directory -Force (Split-Path $target -Parent) | Out-Null
        Copy-Item -LiteralPath (Join-Path $Source $f) -Destination $target -Force
    }
    Write-Output ("  {0} -> {1} ({2}개)" -f $From, $To, $files.Count)
}

Copy-Linked 'skills/requirements-generator' '.claude/skills/requirements-generator'
Copy-Linked 'skills/flowchart-defense' '.claude/skills/flowchart-defense'
Copy-Linked 'skills/ia-builder' '.claude/skills/ia-builder'
Copy-Linked 'skills/qa-master' '.claude/skills/qa-master'
Copy-Linked 'skills/meeting-minutes' '.claude/skills/meeting-minutes'
Copy-Linked 'skills/weekly-report' '.claude/skills/weekly-report'
Copy-Linked 'skills/wbs-generator' '.claude/skills/wbs-generator'
Copy-Linked 'agent/screen-spec-id' 'screen-spec-id'
Copy-Linked 'agent/test-runner' 'test-runner'

$sha = (& git -C $Source rev-parse --short HEAD).Trim()
$day = Get-Date -Format 'yyyy-MM-dd'
$linked = Join-Path $PSScriptRoot 'LINKED.md'
$text = [System.IO.File]::ReadAllText($linked, [System.Text.Encoding]::UTF8)
$text = [regex]::Replace($text, '(?m)^- 기준 커밋: .*$', ('- 기준 커밋: `{0}` ({1} 동기화)' -f $sha, $day))
[System.IO.File]::WriteAllText($linked, $text, (New-Object System.Text.UTF8Encoding $false))
Write-Output "동기화 완료 — 기준 커밋 $sha"
& git -C $PSScriptRoot status --short -- .claude/skills screen-spec-id test-runner LINKED.md
