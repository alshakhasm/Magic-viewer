#!/bin/bash

# Magic Viewer - Spec Kit Integration Setup Script
# This script initializes and runs Magic Viewer with Spec Kit integration

echo "╔════════════════════════════════════════════════════════════╗"
echo "║          Magic Viewer - Spec Kit Integration              ║"
echo "║                   Setup & Launch                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PROJECT_DIR="/Users/Mohammad/Documents/app development folder /Magic viewer"
VENV_PATH="$PROJECT_DIR/.venv"
PYTHON_CMD="$VENV_PATH/bin/python"

echo -e "${BLUE}📍 Project Directory:${NC}"
echo "   $PROJECT_DIR"
echo ""

# Check virtual environment
echo -e "${BLUE}🔍 Checking Virtual Environment...${NC}"
if [ -d "$VENV_PATH" ]; then
    echo -e "${GREEN}✓ Virtual environment found${NC}"
else
    echo -e "${YELLOW}⚠ Virtual environment not found, creating...${NC}"
    python3 -m venv "$VENV_PATH"
fi
echo ""

# Check dependencies
echo -e "${BLUE}📦 Checking Dependencies...${NC}"
cd "$PROJECT_DIR" || exit

required_packages=(
    "vtk"
    "pyvista"
    "PySide6"
    "numpy"
    "pydicom"
    "nibabel"
    "nrrd"
    "spec_kit"
)

missing_packages=()
for package in "${required_packages[@]}"; do
    if ! $PYTHON_CMD -c "import $package" 2>/dev/null; then
        missing_packages+=("$package")
    fi
done

if [ ${#missing_packages[@]} -gt 0 ]; then
    echo -e "${YELLOW}Installing missing packages:${NC}"
    for package in "${missing_packages[@]}"; do
        echo "  - $package"
    done
    echo ""
    $PYTHON_CMD -m pip install --upgrade pip -q
    $PYTHON_CMD -m pip install -r requirements.txt -q
    echo -e "${GREEN}✓ All dependencies installed${NC}"
else
    echo -e "${GREEN}✓ All dependencies already installed${NC}"
fi
echo ""

# Display project structure
echo -e "${BLUE}📁 Project Structure:${NC}"
echo "   magic_viewer/"
echo "   ├── Core Modules (14 files)"
echo "   ├── spec_kit_integration.py (NEW)"
echo "   ├── spec_kit_examples.py (NEW)"
echo "   └── ui_layout.py (ENHANCED)"
echo ""

# Display documentation
echo -e "${BLUE}📚 Documentation:${NC}"
echo "   ├── SPEC_KIT_INTEGRATION.md"
echo "   ├── SPEC_KIT_SUMMARY.md"
echo "   ├── VISUAL_GUIDE.md"
echo "   ├── COMPLETE_INTEGRATION_REPORT.md"
echo "   ├── INTEGRATION_CHECKLIST.md"
echo "   └── README.md"
echo ""

# Display features
echo -e "${BLUE}✨ Features:${NC}"
echo "   ✓ Professional dark theme"
echo "   ✓ 12-color design palette"
echo "   ✓ 5-level typography system"
echo "   ✓ Reusable components"
echo "   ✓ Organized sidebar UI"
echo "   ✓ Ready for VTK integration"
echo ""

# Launch options
echo -e "${BLUE}🚀 Launch Options:${NC}"
echo ""
echo -e "${GREEN}1. Launch Magic Viewer UI${NC}"
echo "   $PYTHON_CMD test_ui.py"
echo ""
echo -e "${GREEN}2. Run application directly${NC}"
echo "   $PYTHON_CMD -m magic_viewer.main"
echo ""
echo -e "${GREEN}3. Enter interactive Python${NC}"
echo "   $PYTHON_CMD"
echo ""

# Ask user
echo -e "${YELLOW}What would you like to do?${NC}"
echo ""
echo "1) Launch Magic Viewer UI"
echo "2) Run application"
echo "3) Show file structure"
echo "4) Show documentation"
echo "5) Exit"
echo ""
read -p "Select option (1-5): " choice

case $choice in
    1)
        echo ""
        echo -e "${GREEN}🎨 Launching Magic Viewer with Spec Kit...${NC}"
        echo ""
        cd "$PROJECT_DIR"
        $PYTHON_CMD test_ui.py
        ;;
    2)
        echo ""
        echo -e "${GREEN}🚀 Running Magic Viewer...${NC}"
        echo ""
        cd "$PROJECT_DIR"
        $PYTHON_CMD -m magic_viewer.main
        ;;
    3)
        echo ""
        echo -e "${BLUE}📁 File Structure:${NC}"
        tree -L 2 "$PROJECT_DIR" 2>/dev/null || find "$PROJECT_DIR" -type f -name "*.py" | head -20
        ;;
    4)
        echo ""
        echo -e "${BLUE}📚 Documentation Files:${NC}"
        ls -lh "$PROJECT_DIR"/*.md
        echo ""
        echo "View with: open filename.md"
        ;;
    5)
        echo ""
        echo -e "${GREEN}Goodbye!${NC}"
        exit 0
        ;;
    *)
        echo -e "${YELLOW}Invalid option. Exiting.${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}✓ Complete!${NC}"
