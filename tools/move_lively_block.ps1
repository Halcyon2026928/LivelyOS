$ErrorActionPreference = 'Stop'
$f = 'D:\灵动窗口_5200\work\c3_dep_20261214\com\android\server\wm\FloatHandleController.smali'
$lines = [IO.File]::ReadAllLines($f)

$labelIdx = -1
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -eq '    :cond_1ce') { $labelIdx = $i; break }
}
if ($labelIdx -lt 0) { throw ':cond_1ce 未找到' }

# 回溯找块起点：.line 1883 且下一行是 OplusZoomSettingsObserver.getInstance()
$startIdx = -1
for ($i = $labelIdx - 1; $i -ge 0; $i--) {
    if ($lines[$i] -eq '    .line 1883' -and $lines[$i + 1] -match 'OplusZoomSettingsObserver;->getInstance') {
        $startIdx = $i
        break
    }
}
if ($startIdx -lt 0) { throw '块起点未找到' }
"块: $($startIdx + 1) .. $labelIdx  (label 在 $($labelIdx + 1))"

$block = @()
for ($i = $startIdx; $i -lt $labelIdx; $i++) { $block += $lines[$i] }
while ($block.Count -gt 0 -and $block[$block.Count - 1] -eq '') { $block = $block[0..($block.Count - 2)] }
"块行数: $($block.Count)  首行=$($block[0])  末行=$($block[-1])"

$out = New-Object System.Collections.Generic.List[string]
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($i -lt $startIdx -or $i -ge $labelIdx) {
        if ($i -eq $labelIdx) {
            $out.Add($lines[$i])
            $out.Add('')
            foreach ($b in $block) { $out.Add($b) }
            $out.Add('')
        } else {
            $out.Add($lines[$i])
        }
    }
    # 跳过原位置的块行
}
[IO.File]::WriteAllText($f, (($out -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding($false)))

$chk = [IO.File]::ReadAllText($f)
"行数: " + ($chk -split "`n").Count
"method数: " + ([regex]::Matches($chk, '(?m)^\.method ')).Count
"cond_lively_skip: " + ([regex]::Matches($chk, 'cond_lively_skip')).Count
$l2 = [IO.File]::ReadAllLines($f)
$li = -1
for ($i = 0; $i -lt $l2.Count; $i++) { if ($l2[$i] -eq '    :cond_1ce') { $li = $i; break } }
"--- 搬移后上下文 ---"
$l2[($li)..($li + 12)] -join "`n"