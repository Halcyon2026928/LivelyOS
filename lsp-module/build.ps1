param(
    [string]$OutDir = ""
)

$ErrorActionPreference = "Stop"
$Root = [IO.Path]::GetFullPath((Split-Path -Parent $MyInvocation.MyCommand.Path))
$Workspace = [IO.Path]::GetFullPath((Join-Path $Root "..\.."))
$Build = [IO.Path]::GetFullPath((Join-Path $Root "build"))
if (-not $Build.StartsWith($Root, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Unsafe build path: $Build"
}
if (Test-Path -LiteralPath $Build) {
    Remove-Item -LiteralPath $Build -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $Build | Out-Null

$AndroidJar = "D:\sdk\platforms\android-34\android.jar"
$BuildTools = "D:\sdk\build-tools\36.0.0"
$Aapt2 = Join-Path $BuildTools "aapt2.exe"
$D8 = Join-Path $BuildTools "d8.bat"
$ZipAlign = Join-Path $BuildTools "zipalign.exe"
$ApkSigner = Join-Path $BuildTools "apksigner.bat"
$JavaHome = "C:\Program Files\Eclipse Adoptium\jdk-25.0.4.101-hotspot"
$Javac = Join-Path $JavaHome "bin\javac.exe"
$Jar = Join-Path $JavaHome "bin\jar.exe"
$LibXposedApi = Join-Path $Root "libs\libxposed-api-101.0.1.jar"
$DebugKey = "C:\Users\m\.android\debug.keystore"

$Compiled = Join-Path $Build "compiled.zip"
$BaseApk = Join-Path $Build "base-unsigned.apk"
$Classes = Join-Path $Build "classes"
$ClassesJar = Join-Path $Build "classes.jar"
$DexDir = Join-Path $Build "dex"
$Unpacked = Join-Path $Build "packed.apk"
$Aligned = Join-Path $Build "aligned.apk"
$Final = Join-Path $Build "livelyport_rmx3820.apk"
$Gen = Join-Path $Build "gen"
New-Item -ItemType Directory -Force -Path $Classes,$DexDir,$Gen | Out-Null

Push-Location $Root
try {
    & $Aapt2 compile --dir "src\main\res" -o "build\compiled.zip"
    $StableIds = Join-Path $env:TEMP "lively_stable_ids.txt"
    [IO.File]::WriteAllLines($StableIds, (Get-Content -LiteralPath "D:\灵动窗口_5200\tools\lively_stable_ids.txt"), (New-Object System.Text.UTF8Encoding($false)))
    & $Aapt2 link -o "build\base-unsigned.apk" -I $AndroidJar --manifest "src\main\AndroidManifest.xml" -A "src\main\assets" --java "build\gen" --stable-ids $StableIds "build\compiled.zip"
    if ($LASTEXITCODE -ne 0) {
        throw "aapt2 link failed with exit code $LASTEXITCODE"
    }
} finally {
    Pop-Location
}

$Sources = @(Get-ChildItem -LiteralPath (Join-Path $Root "src\main\java") -Recurse -Filter *.java | ForEach-Object { $_.FullName })
$Sources += @(Get-ChildItem -LiteralPath $Gen -Recurse -Filter *.java | ForEach-Object { $_.FullName })
& $Javac -encoding UTF-8 --release 17 -cp "$AndroidJar;$LibXposedApi" -d $Classes $Sources
if ($LASTEXITCODE -ne 0) {
    throw "javac failed with exit code $LASTEXITCODE"
}
& $Jar --create --file $ClassesJar -C $Classes .
& $D8 --release --lib $AndroidJar --lib $LibXposedApi --output $DexDir $ClassesJar
if ($LASTEXITCODE -ne 0) {
    throw "d8 failed with exit code $LASTEXITCODE"
}

Copy-Item -LiteralPath $BaseApk -Destination $Unpacked -Force
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$Archive = [IO.Compression.ZipFile]::Open($Unpacked, [IO.Compression.ZipArchiveMode]::Update)
$Entries = @{
    "classes.dex" = (Join-Path $DexDir "classes.dex")
    "META-INF/xposed/java_init.list" = (Join-Path $Root "lsp\META-INF\xposed\java_init.list")
    "META-INF/xposed/module.prop" = (Join-Path $Root "lsp\META-INF\xposed\module.prop")
    "META-INF/xposed/scope.list" = (Join-Path $Root "lsp\META-INF\xposed\scope.list")
}
try {
    foreach ($Name in $Entries.Keys) {
        $Entry = $Archive.CreateEntry($Name, [IO.Compression.CompressionLevel]::Optimal)
        $Writer = $Entry.Open()
        try {
            $Bytes = [IO.File]::ReadAllBytes($Entries[$Name])
            $Writer.Write($Bytes, 0, $Bytes.Length)
        } finally {
            $Writer.Dispose()
        }
    }
} finally {
    $Archive.Dispose()
}

& $ZipAlign -f 4 $Unpacked $Aligned
& $ApkSigner sign --ks $DebugKey --ks-key-alias androiddebugkey --ks-pass pass:android --key-pass pass:android --out $Final $Aligned
& $ApkSigner verify --verbose $Final

if ([string]::IsNullOrWhiteSpace($OutDir)) {
    $OutDir = Join-Path $Workspace "port\out"
}
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$Published = Join-Path $OutDir "livelyport_rmx3820.apk"
Copy-Item -LiteralPath $Final -Destination $Published -Force
Write-Output $Published
