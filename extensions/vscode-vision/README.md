# Vision Studio OS - VSCode Extension

Native IDE integration for Vision Studio OS - AI-first development platform.

## Features

### Commands
- **Run Gate** (`Ctrl+Shift+P` → `Vision: Run Gate`) - Execute all quality gates
- **Normalize PRD** (`Ctrl+Shift+P` → `Vision: Normalize PRD`) - Validate feature.spec.md
- **Run Pipeline** (`Ctrl+Shift+P` → `Vision: Run Pipeline`) - Generate all artifacts

### Real-time PRD Validation (LSP)
- ✅ **Missing sections** - Error when required sections are missing
- ⚠️ **Duplicate sections** - Warning for duplicate section headers
- ℹ️ **Long lines** - Info for lines >200 characters
- 💡 **Quick Fix** - One-click to add missing sections
- 🔍 **Hover** - Section descriptions on hover
- ⌨️ **Auto-complete** - Type `##` for section suggestions

### Status Bar
- Real-time PRD health (GREEN/YELLOW/RED)
- Click to open dashboard (coming soon)

### Auto-normalize
- Automatically validates PRD on save
- Configurable in settings

## Installation

### From Source (Development)

```bash
cd VisionStudioOS/extensions/vscode-vision
npm install
npm run compile
# Press F5 in VSCode to launch Extension Development Host
```

### From VSIX (Production)

```bash
npm run package
code --install-extension vscode-vision-0.1.0.vsix
```

## Quick Start

1. Open VisionStudioOS workspace
2. Open `features/*/feature.spec.md`
3. Start typing - real-time validation appears
4. Type `##` for section auto-complete
5. Hover over sections for descriptions
6. Click 💡 for Quick Fixes

## Usage

### Real-time Validation

As you type in `feature.spec.md`:
- Missing sections show red errors
- Duplicate sections show yellow warnings
- Long lines show blue info

### Quick Fix

1. Click on error diagnostic
2. Click 💡 lightbulb
3. Select "Add [Section] section"
4. Section added automatically

### Auto-complete

1. Type `##` on new line
2. Completion list appears
3. Select section from list
4. Section name inserted

### Hover Information

1. Hover over section header (e.g., `## Purpose`)
2. Description appears
3. Learn what each section should contain

## Configuration

### Settings

```json
{
  "vision.binaryPath": ".vision/bin/vision",
  "vision.autoNormalize": true,
  "vision.showNotifications": true
}
```

### Options

- `vision.binaryPath` - Path to vision binary (default: `.vision/bin/vision`)
- `vision.autoNormalize` - Auto-normalize PRD on save (default: `true`)
- `vision.showNotifications` - Show desktop notifications (default: `true`)

## Requirements

- VSCode 1.85.0 or higher
- Vision Studio OS workspace (contains `.vision/` directory)
- Bash (Windows: Git Bash or WSL)
- PowerShell 5.1+ (Windows, for pipeline)

## Performance

- Extension activation: <500ms
- LSP diagnostics: <50ms
- Memory usage: ~35MB
- No lag or freeze

## Keyboard Shortcuts

- `Ctrl+Shift+P` → `Vision: Run Gate` - Run all gates
- `Ctrl+Shift+P` → `Vision: Normalize PRD` - Validate PRD
- `Ctrl+Shift+P` → `Vision: Run Pipeline` - Generate artifacts
- `Ctrl+S` - Auto-normalize (if enabled)

## Troubleshooting

### Extension not activating
- Check `.vision/` directory exists
- Check VSCode version >= 1.85.0
- Check extension host logs

### LSP not working
- Restart VSCode
- Check file is named `feature.spec.md`
- Check Output → Vision Studio OS

### Commands failing
- Check vision binary exists at `.vision/bin/vision`
- Check workspace is VisionStudioOS
- Check Output channel for errors

## Development

### Build

```bash
npm run compile
```

### Watch Mode

```bash
npm run watch
```

### Test

```bash
# Press F5 in VSCode
# Extension Development Host opens
# Test in new window
```

### Package

```bash
npm run package
```

## Roadmap

### Week 1 (Complete) ✅
- [x] Extension activation
- [x] Basic commands (gate, normalize, pipeline)
- [x] Status bar integration
- [x] LSP server with document sync
- [x] Real-time diagnostics
- [x] Code actions (Quick Fix)
- [x] Hover information
- [x] Auto-completion

### Week 2 (Next)
- [ ] File watcher
- [ ] WebView dashboard
- [ ] Desktop notifications
- [ ] Performance optimization
- [ ] VSIX packaging

## License

MIT

## Support

- Documentation: `docs/phase-4.0-native-ide.md`
- Testing: `TESTING.md`, `E2E-TEST-RESULTS.md`
- Issues: GitHub Issues
