"""
Script to create GitHub repository and push code automatically.
"""
import subprocess
import sys
import json
import urllib.request
import urllib.error
import base64
import getpass

def create_repo_via_api(token, repo_name, description, is_public=True):
    """Create repository via GitHub API."""
    url = "https://api.github.com/user/repos"
    
    data = {
        "name": repo_name,
        "description": description,
        "private": not is_public,
        "auto_init": False,
        "gitignore_template": None,
        "license_template": None
    }
    
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github.v3+json")
    req.add_header("Content-Type", "application/json")
    
    try:
        response = urllib.request.urlopen(req, json.dumps(data).encode())
        if response.status == 201:
            print(f"✓ Repository '{repo_name}' created successfully!")
            return True
        else:
            print(f"✗ Failed to create repository. Status: {response.status}")
            print(response.read().decode())
            return False
    except urllib.error.HTTPError as e:
        error_data = e.read().decode()
        if "already exists" in error_data.lower():
            print(f"✓ Repository '{repo_name}' already exists!")
            return True
        print(f"✗ Error creating repository: {e}")
        print(error_data)
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    repo_name = "Apple-Sharp-3dgs-generator"
    description = "Professional Desktop Application for Converting Images to 3D Gaussian Splatting using Apple's SHARP Model"
    
    print("=" * 70)
    print("GitHub Repository Creator")
    print("=" * 70)
    print()
    print("To create the repository, you need a GitHub Personal Access Token.")
    print("Get one at: https://github.com/settings/tokens")
    print("Required scope: 'repo' (full control of private repositories)")
    print()
    
    token = getpass.getpass("Enter your GitHub Personal Access Token: ")
    
    if not token:
        print("✗ Token is required!")
        return 1
    
    print()
    print("Creating repository...")
    if create_repo_via_api(token, repo_name, description, is_public=True):
        print()
        print("Repository created! Now pushing code...")
        print()
        
        # Push code
        try:
            subprocess.run(["git", "remote", "remove", "origin"], 
                         capture_output=True, check=False)
            subprocess.run(["git", "remote", "add", "origin", 
                          f"https://{token}@github.com/AndriiShramko/{repo_name}.git"],
                         check=True)
            subprocess.run(["git", "branch", "-M", "main"], check=True)
            subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
            print()
            print("=" * 70)
            print("✓ SUCCESS! Code uploaded to GitHub!")
            print("=" * 70)
            print(f"Repository URL: https://github.com/AndriiShramko/{repo_name}")
            return 0
        except subprocess.CalledProcessError as e:
            print(f"✗ Error pushing code: {e}")
            return 1
    else:
        return 1

if __name__ == "__main__":
    sys.exit(main())

