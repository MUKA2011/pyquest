param(
    [int]$Port = 8765,
    [switch]$NoOpen
)

# PyQuest static server for Windows PowerShell (no Python or Node required).
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File tools\serve.ps1

$ErrorActionPreference = "Stop"
$root = [System.IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot))
$rootPrefix = $root.TrimEnd('\') + '\'

$mime = @{
    ".html" = "text/html; charset=utf-8"
    ".css"  = "text/css; charset=utf-8"
    ".js"   = "text/javascript; charset=utf-8"
    ".mjs"  = "text/javascript; charset=utf-8"
    ".json" = "application/json; charset=utf-8"
    ".wasm" = "application/wasm"
    ".zip"  = "application/zip"
    ".svg"  = "image/svg+xml"
    ".png"  = "image/png"
    ".jpg"  = "image/jpeg"
    ".jpeg" = "image/jpeg"
    ".webp" = "image/webp"
    ".ico"  = "image/x-icon"
    ".md"   = "text/markdown; charset=utf-8"
    ".py"   = "text/plain; charset=utf-8"
    ".txt"  = "text/plain; charset=utf-8"
}

function Send-TextResponse {
    param($Response, [int]$StatusCode, [string]$Text)
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text)
    $Response.KeepAlive = $false
    $Response.StatusCode = $StatusCode
    $Response.ContentType = "text/plain; charset=utf-8"
    $Response.Headers.Add("Cache-Control", "no-store, max-age=0")
    $Response.ContentLength64 = $bytes.Length
    $Response.OutputStream.Write($bytes, 0, $bytes.Length)
}

$logPath = $env:PYQUEST_SERVE_LOG

$listener = $null
$chosenPort = $Port
for ($candidate = $Port; $candidate -lt ($Port + 50); $candidate++) {
    $tryListener = New-Object System.Net.HttpListener
    $tryListener.Prefixes.Add("http://localhost:$candidate/")
    try {
        $tryListener.Start()
        $listener = $tryListener
        $chosenPort = $candidate
        break
    } catch {
        try { $tryListener.Close() } catch { }
    }
}

if ($null -eq $listener) {
    Write-Host "No free local port was found. Close the program using the port and try again."
    exit 1
}

$url = "http://localhost:$chosenPort/"
Write-Host ""
Write-Host "  PyQuest - Python 100-level challenge"
Write-Host "  --------------------------------------------"
Write-Host "  Local address : $url"
Write-Host "  Offline mode  : all files are served from this folder."
Write-Host "  Stop server   : press Ctrl+C in this window."
Write-Host ""

if (-not $NoOpen -and -not $env:PYQUEST_NO_OPEN) {
    try { Start-Process $url } catch { }
}

try {
    while ($listener.IsListening) {
        $context = $listener.GetContext()
        $request = $context.Request
        $response = $context.Response
        try {
            $method = $request.HttpMethod
            if ($logPath) {
                Add-Content -Path $logPath -Value ("{0} {1}" -f $method, $request.Url.AbsolutePath)
            }
            if ($method -ne "GET" -and $method -ne "HEAD") {
                Send-TextResponse $response 405 "Method Not Allowed"
                continue
            }

            $urlPath = [System.Uri]::UnescapeDataString($request.Url.AbsolutePath)
            if ($urlPath.EndsWith("/")) { $urlPath += "index.html" }
            $relative = $urlPath.TrimStart("/")
            $candidatePath = [System.IO.Path]::GetFullPath((Join-Path $root $relative))

            if (-not $candidatePath.StartsWith($rootPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
                Send-TextResponse $response 403 "Forbidden"
                continue
            }
            if (-not [System.IO.File]::Exists($candidatePath)) {
                Send-TextResponse $response 404 "404 Not Found"
                continue
            }

            $extension = [System.IO.Path]::GetExtension($candidatePath).ToLowerInvariant()
            $contentType = $mime[$extension]
            if ($null -eq $contentType) { $contentType = "application/octet-stream" }

            $bytes = [System.IO.File]::ReadAllBytes($candidatePath)
            $response.KeepAlive = $false
            $response.StatusCode = 200
            $response.ContentType = $contentType
            $response.Headers.Add("Cache-Control", "no-store, max-age=0")
            $response.ContentLength64 = $bytes.Length
            if ($method -ne "HEAD") {
                $response.OutputStream.Write($bytes, 0, $bytes.Length)
            }
        } catch {
            if ($logPath) {
                Add-Content -Path $logPath -Value ("ERROR {0}" -f $_.Exception.Message)
            }
            try { Send-TextResponse $response 500 "500 Internal Server Error" } catch { }
        } finally {
            try { $response.Close() } catch { }
        }
    }
} finally {
    try { $listener.Stop() } catch { }
    try { $listener.Close() } catch { }
}
