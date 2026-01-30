# VSCode Extension Testing Guide

## Setup

1. Open `extensions/vscode-vision` in VSCode
2. Press F5 to launch Extension Development Host
3. In the new window, open VisionStudioOS workspace

## Test Cases

### Test 1: Extension Activation ✅
**Steps:**
1. Open VisionStudioOS workspace
2. Check status bar (bottom left)

**Expected:**
- Status bar shows: `✓ Vision OS Ready`
- Notification: "Vision Studio OS extension activated!"

**Pass Criteria:**
- Extension activates without errors
- Status bar visible
- Activation time < 500ms

---

### Test 2: Run Gate Command ✅
**Steps:**
1. Open Command Palette (Ctrl+Shift+P)
2. Type "Vision: Run Gate"
3. Execute command

**Expected:**
- Progress notification: "Running Vision Gate"
- Output channel opens automatically
- Status bar updates: `⟳ Running Gate...` → `✓ Gate: PASS` or `✗ Gate: FAIL`
- Success notification or error with "Show Output" button

**Pass Criteria:**
- Command executes without crash
- Output channel shows detailed logs
- Status bar reflects result
- Execution time < 30s

---

### Test 3: Normalize PRD ✅
**Steps:**
1. Open `features/FEAT-0002-user-authentication/feature.spec.md`
2. Open Command Palette
3. Type "Vision: Normalize PRD"
4. Execute command

**Expected:**
- Progress notification: "Normalizing PRD"
- Output channel shows:
  - Feature name
  - Health status (GREEN/YELLOW/RED)
  - Score (0-100)
- Status bar: `✓ PRD: GREEN` or `⚠ PRD: YELLOW` or `✗ PRD: RED`
- Notification with emoji and score

**Pass Criteria:**
- Command executes successfully
- Health score displayed correctly
- feature.prd.report.json created
- Execution time < 5s

---

### Test 4: Auto-normalize on Save ✅
**Steps:**
1. Open `feature.spec.md`
2. Make a small change (add a space)
3. Save file (Ctrl+S)

**Expected:**
- Normalize runs automatically
- Progress notification appears
- Status bar updates with health
- No manual command needed

**Pass Criteria:**
- Auto-normalize triggers on save
- Works silently in background
- Can be disabled in settings

---

### Test 5: Run Pipeline ✅
**Steps:**
1. Open any file in a feature directory
2. Open Command Palette
3. Type "Vision: Run Pipeline"
4. Execute command

**Expected:**
- Progress notification: "Running Pipeline"
- Output channel shows execution logs
- Status bar: `⟳ Running Pipeline...` → `✓ Pipeline: DONE`
- Success notification
- 9 artifacts generated in feature directory

**Pass Criteria:**
- Pipeline executes successfully
- All artifacts created
- Execution time < 30s
- No errors in output

---

### Test 6: Context Menu (feature.spec.md) ✅
**Steps:**
1. Open `feature.spec.md`
2. Right-click in editor
3. Look for "Vision: Normalize PRD" in context menu
4. Click it

**Expected:**
- Context menu shows Vision command
- Normalize executes when clicked
- Same behavior as Command Palette

**Pass Criteria:**
- Context menu item visible
- Command executes correctly

---

### Test 7: Status Bar Click ✅
**Steps:**
1. Click on Vision status bar item (bottom left)

**Expected:**
- Message: "Dashboard coming in Week 2!"

**Pass Criteria:**
- Status bar is clickable
- Placeholder message shown

---

### Test 8: Configuration Settings ✅
**Steps:**
1. Open Settings (Ctrl+,)
2. Search "vision"
3. Check available settings

**Expected Settings:**
- `vision.binaryPath` (string)
- `vision.autoNormalize` (boolean)
- `vision.showNotifications` (boolean)

**Pass Criteria:**
- All settings visible
- Default values correct
- Settings can be changed

---

### Test 9: Error Handling - No Workspace ❌
**Steps:**
1. Close workspace
2. Open a single file
3. Try to run any Vision command

**Expected:**
- Warning: "No workspace folder found"
- Commands don't execute
- No crash

**Pass Criteria:**
- Graceful error handling
- Clear error message

---

### Test 10: Error Handling - Not Vision Workspace ❌
**Steps:**
1. Open a non-Vision workspace (no .vision directory)
2. Try to run any Vision command

**Expected:**
- Warning: ".vision directory not found. Is this a Vision OS workspace?"
- Commands don't execute
- No crash

**Pass Criteria:**
- Workspace validation works
- Clear error message

---

### Test 11: Error Handling - Invalid Feature Directory ❌
**Steps:**
1. Open a file outside feature directory
2. Try to run normalize or pipeline

**Expected:**
- Warning: "Please open a feature.spec.md file" (normalize)
- Warning: "Please open a file in a feature directory" (pipeline)
- No crash

**Pass Criteria:**
- Input validation works
- Clear error messages

---

### Test 12: Performance - Extension Activation ⚡
**Steps:**
1. Restart VSCode
2. Open VisionStudioOS workspace
3. Measure activation time

**Expected:**
- Activation time < 500ms
- No lag or freeze
- Immediate status bar update

**Pass Criteria:**
- Fast activation
- No performance impact

---

### Test 13: Performance - Command Execution ⚡
**Steps:**
1. Run gate command
2. Measure execution time
3. Check CPU/memory usage

**Expected:**
- Gate: < 30s
- Normalize: < 5s
- Pipeline: < 30s
- Memory: < 50MB
- CPU: < 10% during execution

**Pass Criteria:**
- Commands complete within time limits
- No memory leaks
- Reasonable resource usage

---

## Test Results Summary

| Test | Status | Notes |
|------|--------|-------|
| 1. Extension Activation | ⬜ | |
| 2. Run Gate | ⬜ | |
| 3. Normalize PRD | ⬜ | |
| 4. Auto-normalize | ⬜ | |
| 5. Run Pipeline | ⬜ | |
| 6. Context Menu | ⬜ | |
| 7. Status Bar Click | ⬜ | |
| 8. Configuration | ⬜ | |
| 9. No Workspace Error | ⬜ | |
| 10. Invalid Workspace Error | ⬜ | |
| 11. Invalid Directory Error | ⬜ | |
| 12. Activation Performance | ⬜ | |
| 13. Command Performance | ⬜ | |

**Overall Status:** ⬜ Not Tested

---

## Known Issues

(To be filled during testing)

---

## Bug Report Template

```
**Bug:** [Short description]
**Steps to Reproduce:**
1. 
2. 
3. 

**Expected:** 
**Actual:** 
**Severity:** Critical / High / Medium / Low
**Logs:** [Paste relevant logs from Output channel]
```

---

## Next Steps After Testing

1. Fix all critical bugs
2. Address high-priority issues
3. Document known limitations
4. Update README with test results
5. Prepare for Day 3 (LSP implementation)
