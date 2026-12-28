param(
    [string]$Mesaj = 'Actualizare'
)

git status -s
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$modificari = git status --porcelain
if ($modificari) {
    git add -A
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    git commit -m $Mesaj
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} else {
    Write-Host 'Nu sunt modificari de salvat.'
}

if (git remote) {
    git push
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} else {
    Write-Host 'Nu exista un remote Git configurat.'
}
