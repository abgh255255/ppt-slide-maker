param(
    [Parameter(Mandatory=$true)][string]$Pptx,
    [Parameter(Mandatory=$true)][string]$Pdf,
    [string]$InspectJson = ""
)
# Export a presentation to PDF with real PowerPoint (faithful rendering, used for QA)
# and optionally write a JSON inspection report (transitions, animations).
$ErrorActionPreference = "Stop"
$ppt = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
    $pres = $ppt.Presentations.Open($Pptx, $true, $false, $false)
    $pdfDir = Split-Path -Parent $Pdf
    if ($pdfDir -and -not (Test-Path $pdfDir)) { New-Item -ItemType Directory -Force -Path $pdfDir | Out-Null }
    $pres.SaveAs($Pdf, 32)
    if ($InspectJson) {
        $slides = @()
        $i = 0
        foreach ($s in $pres.Slides) {
            $i++
            $effects = @()
            $seq = $s.TimeLine.MainSequence
            for ($k = 1; $k -le $seq.Count; $k++) {
                $e = $seq.Item($k)
                $shapeName = ""
                try { $shapeName = $e.Shape.Name } catch {}
                $effects += [ordered]@{
                    type = [int]$e.EffectType
                    shape = $shapeName
                    trigger = [int]$e.Timing.TriggerType
                    duration = [double]$e.Timing.Duration
                }
            }
            $slides += [ordered]@{
                index = $i
                shapes = $s.Shapes.Count
                effects = $effects
                effect_count = $effects.Count
                entry_effect = [int]$s.SlideShowTransition.EntryEffect
                duration_ms = [int]$s.SlideShowTransition.Duration
                advance_on_click = [bool]$s.SlideShowTransition.AdvanceOnClick
                advance_on_time = [bool]$s.SlideShowTransition.AdvanceOnTime
            }
        }
        $report = [ordered]@{
            source = $Pptx
            slides = $slides
            slide_count = $slides.Count
            has_notes = ($pres.HasNotesPages -eq -1)
        }
        $json = $report | ConvertTo-Json -Depth 6
        [System.IO.File]::WriteAllText($InspectJson, $json, (New-Object System.Text.UTF8Encoding($false)))
    }
    Write-Output "EXPORT_OK"
}
catch {
    Write-Error ("EXPORT_FAILED: " + $_.Exception.Message)
    exit 1
}
finally {
    if ($pres) { try { $pres.Close() } catch {} }
    try { $ppt.Quit() } catch {}
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
