# Spec Kit Integration - Visual Guide

## 🎨 Design System at a Glance

### Color Palette Visualization

```
PRIMARY COLORS
┌─────────────────────────────────────┐
│ Primary         #0e639c             │ ← Main actions
│ Primary Hover   #1177bb             │ ← Button hover
│ Primary Active  #0a4a7f             │ ← Button press
└─────────────────────────────────────┘

NEUTRAL COLORS
┌─────────────────────────────────────┐
│ Background      #1e1e1e             │ ← Main bg
│ Surface         #2d2d2d             │ ← Cards
│ Border          #3c3c3c             │ ← Borders
└─────────────────────────────────────┘

TEXT COLORS
┌─────────────────────────────────────┐
│ Text            #e0e0e0             │ ← Primary text
│ Text Secondary  #999999             │ ← Secondary text
└─────────────────────────────────────┘

STATE COLORS
┌─────────────────────────────────────┐
│ Success         #4ec9b0             │ ← Green/OK
│ Warning         #ce9178             │ ← Orange/Caution
│ Error           #f48771             │ ← Red/Problem
│ Accent          #569cd6             │ ← Light blue
└─────────────────────────────────────┘
```

### Typography Hierarchy

```
DISPLAY
╔════════════════════════════════════════╗
║                                        ║
║    This is 24px Bold Display Text      ║
║    (Large titles, page headers)        ║
║                                        ║
╚════════════════════════════════════════╝

HEADING
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ This is 18px Bold Heading Text      ┃
┃ (Section titles, major groups)      ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

SUBHEADING
┌──────────────────────────────────────┐
│ This is 14px Bold Subheading Text   │
│ (Group titles, subsections)          │
└──────────────────────────────────────┘

BODY
├─ This is 11px Normal Body Text
├─ (Regular text, labels)
└─ Most common text size

SMALL
└─ This is 9px Normal Small Text (captions, hints)
```

## 🧩 Component Structure

### SpecKitButton

```
┌──────────────────────┐
│                      │
│  📁 Load Volume      │ ← Default
│                      │
└──────────────────────┘
     ↓ Hover
┌──────────────────────┐
│                      │
│  📁 Load Volume      │ ← Lighter blue
│                      │
└──────────────────────┘
     ↓ Pressed
┌──────────────────────┐
│                      │
│  📁 Load Volume      │ ← Darker blue
│                      │
└──────────────────────┘
```

### SpecKitLabel

```
Display  → Large titles, page headers
Heading  → Section titles, major groups
Subheading → Group titles, subsections  
Body → Regular text, descriptions
Small → Captions, hints, small text
```

### SpecKitCard

```
┌────────────────────────────────────┐
│ Card Title (14px Bold)             │
├────────────────────────────────────┤
│                                    │
│  • Content                         │
│  • More content                    │
│  • Widget 1                        │
│  • Widget 2                        │
│                                    │
└────────────────────────────────────┘
```

## 🎯 UI Layout Breakdown

### Main Window (1400 x 900)

```
┌─────────────────────────────────────────────────────────────┐
│ Magic Viewer                                       [_][□][×] │
├──────────────────┬──────────────────────────────────────────┤
│                  │ ↺ Reset View  ⊡ Fit All                 │
│ SIDEBAR          ├──────────────────────────────────────────┤
│ (280px wide)     │                                          │
│                  │                                          │
│ Magic Viewer     │                                          │
│ (Title)          │          3D VIEWER CANVAS                │
│                  │                                          │
│ ┌──────────────┐ │       (VTK/PyVista Integration)         │
│ │ File        │ │                                          │
│ │ Operations  │ │                                          │
│ ├──────────────┤ │                                          │
│ │📁 Load Vol  │ │                                          │
│ │📦 Load Seg  │ │                                          │
│ │📂 Open Sess │ │                                          │
│ └──────────────┘ │                                          │
│                  │                                          │
│ ┌──────────────┐ │                                          │
│ │ View Presets│ │                                          │
│ ├──────────────┤ │                                          │
│ │ Bone      ▼ │ │                                          │
│ └──────────────┘ │                                          │
│                  │                                          │
│ ┌──────────────┐ │                                          │
│ │    Tools    │ │                                          │
│ ├──────────────┤ │                                          │
│ │☑ Clipping   │ │                                          │
│ │📍 Slice Mark│ │                                          │
│ │📸 Snapshot  │ │                                          │
│ │💾 Save Sess │ │                                          │
│ └──────────────┘ │                                          │
│                  │                                          │
│ ┌──────────────┐ │                                          │
│ │   Library   │ │                                          │
│ ├──────────────┤ │  Status: Ready                         │
│ │🗂️ Browse    │ │                                          │
│ └──────────────┘ │                                          │
│                  │                                          │
└──────────────────┴──────────────────────────────────────────┘
```

## 📊 Component Hierarchy

```
MagicViewerUI (QMainWindow)
├── main_widget (QWidget)
│   ├── main_layout (QHBoxLayout)
│   │   ├── sidebar_widget (QWidget)
│   │   │   └── sidebar_layout (QVBoxLayout)
│   │   │       ├── title (SpecKitLabel)
│   │   │       ├── file_group (QGroupBox)
│   │   │       │   ├── load_volume_btn (QPushButton)
│   │   │       │   ├── load_seg_btn (QPushButton)
│   │   │       │   └── load_session_btn (QPushButton)
│   │   │       ├── presets_group (QGroupBox)
│   │   │       │   ├── preset_combo (QComboBox)
│   │   │       │   └── label (QLabel)
│   │   │       ├── tools_group (QGroupBox)
│   │   │       │   ├── clipping_check (QCheckBox)
│   │   │       │   ├── slice_node_btn (QPushButton)
│   │   │       │   ├── snapshot_btn (QPushButton)
│   │   │       │   └── save_session_btn (QPushButton)
│   │   │       ├── library_group (QGroupBox)
│   │   │       │   └── library_btn (QPushButton)
│   │   │       └── stretch
│   │   └── viewer_widget (QWidget)
│   │       └── viewer_layout (QVBoxLayout)
│   │           ├── toolbar (QHBoxLayout)
│   │           │   ├── reset_view_btn (QPushButton)
│   │           │   ├── fit_all_btn (QPushButton)
│   │           │   └── stretch
│   │           ├── viewer_canvas (QLabel) ← Replace with VTK
│   │           └── status_label (QLabel)
```

## 🎨 Styling Examples

### Button States

```
DEFAULT
┌────────────────────┐
│  📁 Load Volume    │  Background: #0e639c
│                    │  Text: #e0e0e0
└────────────────────┘

HOVER (cursor over)
┌────────────────────┐
│  📁 Load Volume    │  Background: #1177bb
│                    │  Text: #e0e0e0
└────────────────────┘

PRESSED (clicked)
┌────────────────────┐
│  📁 Load Volume    │  Background: #0a4a7f
│                    │  Text: #e0e0e0
└────────────────────┘

FOCUS (keyboard)
┌────────────────────┐
│  📁 Load Volume    │  Border: 2px #569cd6
│                    │  Outline offset: 2px
└────────────────────┘
```

### Group Box

```
┌─────────────────────────────┐
│ File Operations             │  ← Title (bold)
├─────────────────────────────┤
│ • Load Volume               │
│ • Load Segmentation         │  ← Content
│ • Open Session              │
└─────────────────────────────┘
  Border: 1px #3c3c3c
  Border Radius: 6px
  Background: transparent
```

### Combo Box

```
DEFAULT
┌────────────────────────────┐
│ Bone                      ▼│  Background: #2d2d2d
└────────────────────────────┘  Border: 1px #3c3c3c

HOVER
┌────────────────────────────┐
│ Bone                      ▼│  Border: 1px #0e639c
└────────────────────────────┘
```

### Checkbox

```
UNCHECKED
☐ Enable Clipping Planes    ← Border: 1px #3c3c3c

CHECKED
☑ Enable Clipping Planes    ← Background: #0e639c
                               Border: 1px #0e639c

HOVER
☐ Enable Clipping Planes    ← Border: 1px #0e639c
```

## 🔄 Theme Application Flow

```
Application Start
    ↓
SpecKitTheme.get_stylesheet()
    ↓
QApplication.setStyleSheet()
    ↓
All Widgets Styled Automatically
    ↓
Professional Dark Theme Applied
    ↓
Ready for User Interaction
```

## 📱 Responsive Design Notes

- **Sidebar**: Fixed width (280px)
- **Viewer**: Flexible (remaining space)
- **Minimum window**: 1400 x 900
- **Scales gracefully**: Larger monitors expand viewer area
- **Touch-friendly**: Buttons min 36px height

## 🎯 Key Design Decisions

1. **Dark Theme**
   - Reduces eye strain (important for medical viewers)
   - Professional appearance
   - Better contrast for 3D visualization

2. **Blue Primary Color (#0e639c)**
   - Medical/professional association
   - Good contrast on dark background
   - Matches clinical software aesthetics

3. **Consistent Spacing**
   - 12px margins
   - 8px padding
   - 6px border radius
   - Cohesive, polished appearance

4. **Typography Hierarchy**
   - 5 levels for clear information architecture
   - Consistent font (Arial) for clarity
   - Size and weight distinguish levels

5. **Component Reusability**
   - Single theme file controls all styling
   - Easy to customize globally
   - Consistent across application

---

**Visual Guide Complete** ✅
Use this as reference when working with Spec Kit components!
