# sync-skills.ps1
# 정본 skills/ 를 각 에이전트의 .claude/skills/ 로 복사해 자동 로드하도록 한다.
# agent/<이름>/.claude/skills/ 는 .gitignore 처리되어 있으므로(생성물), 클론 후 한 번 실행한다.
#   PowerShell:  ./sync-skills.ps1
#
# 새 에이전트가 이 스킬들을 쓰려면 아래 $agents 목록에 폴더명을 추가한다.
# 맨 위에 SKILL.md 가 없는 폴더(외부 리포 백업 ui-ux-pro-max-skill)는 복사하지 않는다.

$root   = $PSScriptRoot
$src    = Join-Path $root 'skills'
$agents = @('proposal', 'feature-spec-sb', 'test-runner')   # 스킬을 받을 agent/<이름> 목록

if (-not (Test-Path $src)) { Write-Error "정본 폴더가 없습니다: $src"; exit 1 }

foreach ($a in $agents) {
  if (-not (Test-Path (Join-Path $root "agent/$a"))) { continue }   # 이 리포에 없는 하네스는 건너뜀(공유 리포)
  $dst = Join-Path $root "agent/$a/.claude/skills"
  if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
  New-Item -ItemType Directory -Force -Path $dst | Out-Null
  Get-ChildItem $src |
    Where-Object { -not ($_.PSIsContainer -and -not (Test-Path (Join-Path $_.FullName 'SKILL.md'))) } |
    ForEach-Object { Copy-Item -Recurse -Force $_.FullName $dst }
  Write-Host "Synced skills -> agent/$a/.claude/skills/"
  Get-ChildItem $dst -Directory | ForEach-Object { Write-Host "  - $($_.Name)" }
}

# mod(Claude Code hooks module 플러그인)도 하네스 폴더에 다시 설치한다 — 위에서 .claude/skills/ 를 비웠기 때문 (mods/README.md · mods/install.sh 와 같은 동작)
$mods = Join-Path $root 'mods'
$modAgents = @('proposal', 'test-runner', 'screen-spec-id')
$claudeHome = if ($env:CLAUDE_HOME) { $env:CLAUDE_HOME } else { Join-Path $HOME '.claude' }
if (Test-Path $mods) {
  Get-ChildItem $mods -Directory | Where-Object { Test-Path (Join-Path $_.FullName '.claude-plugin/plugin.json') } | ForEach-Object {
    $m = $_
    if (Test-Path (Join-Path $claudeHome "skills/$($m.Name)")) { Write-Host "mod $($m.Name): 전역 설치본 있음 -> 하네스 폴더 설치 생략"; return }
    foreach ($a in $modAgents) {
      if (-not (Test-Path (Join-Path $root "agent/$a"))) { continue }
      $t = Join-Path $root "agent/$a/.claude/skills/$($m.Name)"
      if (Test-Path $t) { Remove-Item -Recurse -Force $t }
      New-Item -ItemType Directory -Force -Path (Split-Path $t) | Out-Null
      Copy-Item -Recurse -Force $m.FullName $t
      $types = Join-Path $t '.claude-plugin/types'
      if (Test-Path $types) { Remove-Item -Recurse -Force $types }
      Write-Host "mod $($m.Name) -> agent/$a/.claude/skills/$($m.Name)"
    }
  }
}
