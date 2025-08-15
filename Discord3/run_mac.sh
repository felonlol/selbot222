#!/bin/bash
# Discord Bot Startup Script for Mac/Linux

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to log errors
log_error() {
    local error_msg="$1"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "--- CRASH LOG: $timestamp ---" >> crash_log.txt
    echo "Error: $error_msg" >> crash_log.txt
    echo "Platform: $(uname -s) $(uname -r)" >> crash_log.txt
    echo "--- END OF LOG ---" >> crash_log.txt
    echo "" >> crash_log.txt
}

# Error handler
handle_error() {
    local exit_code=$?
    if [ $exit_code -ne 0 ]; then
        log_error "Script exited with code $exit_code"
        echo -e "${RED}❌ Bot crashed. Error logged to crash_log.txt${NC}"
        echo -e "${RED}Press any key to continue...${NC}"
        read -n 1 -s
    fi
    exit $exit_code
}

# Set error trap
trap handle_error EXIT

echo -e "${GREEN}🚀 Starting Discord Bot (Mac/Linux)...${NC}"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.8 or higher.${NC}"
    log_error "Python 3 not found on system"
    exit 1
fi

# Check if we're in a virtual environment, if not create one
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo -e "${YELLOW}📦 Setting up virtual environment...${NC}"
    
    # Create virtual environment if it doesn't exist
    if [ ! -d ".venv" ]; then
        if ! python3 -m venv .venv; then
            echo -e "${RED}❌ Failed to create virtual environment${NC}"
            log_error "Failed to create virtual environment"
            exit 1
        fi
    fi
    
    # Activate virtual environment
    source .venv/bin/activate
    echo -e "${GREEN}✅ Virtual environment activated${NC}"
else
    echo -e "${GREEN}✅ Already in virtual environment${NC}"
fi

# Install/upgrade pip
echo -e "${YELLOW}📦 Updating pip...${NC}"
if ! python -m pip install --upgrade pip --quiet; then
    echo -e "${YELLOW}⚠️ Pip upgrade failed, continuing anyway...${NC}"
fi

# Create Mac-specific requirements (excluding Windows-only packages)
echo -e "${YELLOW}📦 Preparing Mac/Linux dependencies...${NC}"
cat > requirements_mac.txt << EOF
# Discord Bot Dependencies - Mac/Linux
aiohttp>=3.8.0
Pillow>=9.0.0
colorama>=0.4.4
pycryptodome>=3.15.0
urllib3>=1.26.0
pyaes>=1.6.1
requests>=2.28.0
openai>=1.0.0
aiosqlite>=0.19.0
cachetools>=5.3.0
python-dotenv>=1.0.0
EOF

# Install requirements
echo -e "${YELLOW}📦 Installing dependencies...${NC}"
if ! pip install -r requirements_mac.txt --quiet; then
    echo -e "${RED}❌ Failed to install some dependencies${NC}"
    log_error "Failed to install Python dependencies"
    exit 1
fi
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Clean up temporary requirements file
rm requirements_mac.txt

# Run the bot
echo -e "${GREEN}🤖 Starting Discord Bot...${NC}"
python main.py
    read -n 1
fi
