#!/bin/bash

# =============================================
# Deployment Script for Pharmacy Map Application
# For Ubuntu/Linux systems
# =============================================

set -e  # Exit on error

echo "🚀 Starting Pharmacy Map Application Deployment..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
    echo -e "${RED}❌ Please do not run this script as root${NC}"
    exit 1
fi

# Update system
echo -e "${YELLOW}📦 Updating system packages...${NC}"
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
echo -e "${YELLOW}🐍 Installing Python and dependencies...${NC}"
sudo apt install python3 python3-pip python3-venv unixodbc unixodbc-dev -y

# Install Microsoft ODBC Driver for SQL Server
echo -e "${YELLOW}💾 Installing Microsoft ODBC Driver for SQL Server...${NC}"
if ! odbcinst -q -d | grep -q "ODBC Driver 17 for SQL Server"; then
    curl https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
    curl https://packages.microsoft.com/config/ubuntu/$(lsb_release -rs)/prod.list | sudo tee /etc/apt/sources.list.d/mssql-release.list
    sudo apt update
    sudo ACCEPT_EULA=Y apt install msodbcsql17 -y
    echo -e "${GREEN}✓ ODBC Driver installed${NC}"
else
    echo -e "${GREEN}✓ ODBC Driver already installed${NC}"
fi

# Create virtual environment
echo -e "${YELLOW}🔧 Setting up virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment and install dependencies
echo -e "${YELLOW}📚 Installing Python packages...${NC}"
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✓ Python packages installed${NC}"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚙️  Creating .env file...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit .env file with your database credentials${NC}"
    echo -e "${YELLOW}   Run: nano .env${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

echo ""
echo -e "${GREEN}✅ Deployment completed successfully!${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Edit .env file with your database credentials:"
echo "   nano .env"
echo ""
echo "2. Execute database schema in SQL Server:"
echo "   sqlcmd -S your-server -U your-user -P your-password -i database/schema.sql"
echo ""
echo "3. Start the application:"
echo "   source venv/bin/activate"
echo "   python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo -e "${GREEN}🌐 Application will be available at: http://localhost:8000${NC}"
