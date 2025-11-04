#!/bin/bash
git init

# Crée le .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
logs/*.log
*.log

# Data
data/output/*
!data/output/.gitkeep

# OS
.DS_Store
Thumbs.db

# Testing
.pytest_cache/
.coverage
htmlcov/
EOF

#Mon git add . avec un commit et un push
git add .
git commit -m "J'ai recopié l'intégralité du projet qui était en privé sur un autre compte git, erreur de ma part;"
git remote add origin https://github.com/HE11032006/Analyseur_avis_client.git
git branch -M main
git push -u origin main