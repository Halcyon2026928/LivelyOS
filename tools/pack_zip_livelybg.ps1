$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression

$baseZip = 'E:\灵动坞OS\安装包\灵动窗口RMX5200_v5.0.5_关闭不动悬浮球显隐_20261215.zip'
$newJar  = 'D:\灵动窗口_5200\work\out\oplus-services_livelybg_20261215.jar'
$outZip  = 'E:\灵动坞OS\安装包\灵动窗口RMX5200_v5.0.5_静态卡后台运行按官方_20261215.zip'

if (Test-Path -LiteralPath $outZip) { throw 'target zip exists, do not overwrite' }
Copy-Item -LiteralPath $baseZip -Destination $outZip

$jarBytes = [System.IO.File]::ReadAllBytes($newJar)

$zip = [System.IO.Compression.ZipFile]::Open($outZip, [System.IO.Compression.ZipArchiveMode]::Update)
$old = $zip.GetEntry('payload/framework/oplus-services.jar')
if ($old) { $old.Delete() }
$e = $zip.CreateEntry('payload/framework/oplus-services.jar', [System.IO.Compression.CompressionLevel]::Optimal)
$s = $e.Open(); $s.Write($jarBytes, 0, $jarBytes.Length); $s.Close()
$zip.Dispose()

"zip: $outZip"
"zip 大小: " + (Get-Item -LiteralPath $outZip).Length
"zip md5 : " + (Get-FileHash -LiteralPath $outZip -Algorithm MD5).Hash.ToLower()

$z = [System.IO.Compression.ZipFile]::OpenRead($outZip)
foreach ($n in 'module.prop','payload/framework/services.jar','payload/framework/oplus-services.jar','payload/livelyport_rmx3820.apk','post-fs-data.sh','service.sh') {
    $en = $z.GetEntry($n)
    if ($en) { "$n = $($en.Length) B" } else { "缺失: $n" }
}
$z.Dispose()