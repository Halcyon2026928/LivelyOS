$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression

$baseJar = 'D:\灵动窗口_5200\work\out\oplus-services_ballskip_20261215.jar'
$newDex  = 'D:\灵动窗口_5200\work\out\classes3_livelybg_20261215.dex'
$outJar  = 'D:\灵动窗口_5200\work\out\oplus-services_livelybg_20261215.jar'

Copy-Item -LiteralPath $baseJar -Destination $outJar -Force

$dexBytes = [System.IO.File]::ReadAllBytes($newDex)

$zip = [System.IO.Compression.ZipFile]::Open($outJar, [System.IO.Compression.ZipArchiveMode]::Update)
$old = $zip.GetEntry('classes3.dex')
if ($old) { $old.Delete() }
$entry = $zip.CreateEntry('classes3.dex', [System.IO.Compression.CompressionLevel]::Optimal)
$s = $entry.Open()
$s.Write($dexBytes, 0, $dexBytes.Length)
$s.Close()
$zip.Dispose()

"jar 输出: $outJar"
"jar md5: " + (Get-FileHash -LiteralPath $outJar -Algorithm MD5).Hash.ToLower()
"jar 大小: " + (Get-Item -LiteralPath $outJar).Length

# 校验内层
$z = [System.IO.Compression.ZipFile]::OpenRead($outJar)
foreach ($name in 'classes3.dex','classes4.dex') {
    $e = $z.GetEntry($name)
    $ms = New-Object System.IO.MemoryStream
    $e.Open().CopyTo($ms)
    $b = $ms.ToArray()
    $md5 = [System.BitConverter]::ToString((New-Object System.Security.Cryptography.MD5CryptoServiceProvider).ComputeHash($b)).Replace('-','').ToLower()
    "$name 大小=$($b.Length) md5=$md5"
}
$z.Dispose()