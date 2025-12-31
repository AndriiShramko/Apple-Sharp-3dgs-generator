# PowerShell script to create GitHub repo and upload code
$ErrorActionPreference = "Continue"

$repoName = "Apple-Sharp-3dgs-generator"
$description = "Professional Desktop Application for Converting Images to 3D Gaussian Splatting using Apple's SHARP Model"
$username = "AndriiShramko"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub Repository Creator & Uploader" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if remote exists
$null = git remote get-url origin 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "Remote 'origin' exists. Removing..." -ForegroundColor Yellow
    git remote remove origin
}

# Ensure main branch
$currentBranch = git branch --show-current 2>&1
if ($currentBranch -ne "main") {
    Write-Host "Renaming branch to 'main'..." -ForegroundColor Yellow
    git branch -M main 2>&1 | Out-Null
}

Write-Host ""
Write-Host "To create the repository, you need a GitHub Personal Access Token." -ForegroundColor Yellow
Write-Host "Get one at: https://github.com/settings/tokens" -ForegroundColor Yellow
Write-Host "Required scope: 'repo' (full control)" -ForegroundColor Yellow
Write-Host ""
$token = Read-Host "Enter your GitHub Personal Access Token" -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($token)
$tokenPlain = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

if ([string]::IsNullOrWhiteSpace($tokenPlain)) {
    Write-Host "Token is required!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Creating repository on GitHub..." -ForegroundColor Yellow

# Create repository via GitHub API
$headers = @{
    "Authorization" = "token $tokenPlain"
    "Accept" = "application/vnd.github.v3+json"
}

$body = @{
    name = $repoName
    description = $description
    private = $false
    auto_init = $false
} | ConvertTo-Json

$created = $false
try {
    $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $headers -Body $body -ContentType "application/json"
    Write-Host "Repository created successfully!" -ForegroundColor Green
    $created = $true
}
catch {
    $statusCode = $_.Exception.Response.StatusCode.value__
    if ($statusCode -eq 422) {
        Write-Host "Repository already exists!" -ForegroundColor Green
        $created = $true
    }
    else {
        Write-Host "Error creating repository" -ForegroundColor Red
        Write-Host "Status: $statusCode" -ForegroundColor Red
        Write-Host $_.Exception.Message -ForegroundColor Red
        exit 1
    }
}

if (-not $created) {
    Write-Host "Failed to create repository" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Configuring git remote..." -ForegroundColor Yellow

# Configure remote with token
$remoteUrl = "https://${tokenPlain}@github.com/${username}/${repoName}.git"
$null = git remote add origin $remoteUrl 2>&1
if ($LASTEXITCODE -ne 0) {
    $null = git remote set-url origin $remoteUrl 2>&1
}

Write-Host "Pushing code to GitHub..." -ForegroundColor Yellow

# Push code
git push -u origin main 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "SUCCESS! Code uploaded to GitHub!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Repository URL: https://github.com/${username}/${repoName}" -ForegroundColor Cyan
    Write-Host ""
    
    # Clean up token from remote URL
    git remote set-url origin "https://github.com/${username}/${repoName}.git"
    Write-Host "Remote URL cleaned" -ForegroundColor Green
}
else {
    Write-Host "Error pushing code" -ForegroundColor Red
    exit 1
}
