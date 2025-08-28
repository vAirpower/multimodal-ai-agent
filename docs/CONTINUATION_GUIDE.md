# Continuation Guide

## When AI Context Resets

### Quick Recovery (< 5 minutes)

1. **Read State**
   ```bash
   cat PROJECT_STATE.yaml | head -50
   ```

2. **Check Last Activity**
   ```bash
   git log --oneline -5
   ls -la .checkpoints/
   ```

3. **Resume Work**
   ```bash
   python scripts/resume_from_checkpoint.py
   ```

### Key Files to Review

1. **PROJECT_STATE.yaml** - Overall progress tracking
2. **.checkpoints/** - Detailed checkpoint data
3. **ERROR_LOG.md** - Recent issues and fixes
4. **git log** - Recent commits
5. **.env** - Configuration (check if exists)

### Current Phase Status

Check `PROJECT_STATE.yaml` for:
- Current phase (1-4)
- Last completed checkpoint
- Next steps
- Blocking issues

### Testing Status

```bash
# Run tests for completed components
pytest tests/ -v --tb=short

# Check coverage
pytest --cov=backend tests/
```

### Common Recovery Scenarios

1. **Mid-Implementation**
   - Check git status
   - Review partial files
   - Continue or rollback

2. **Post-Error**
   - Read ERROR_LOG.md
   - Apply fixes
   - Rerun failed checkpoint

3. **Unknown State**
   - Run health_check.py
   - Review all checkpoints
   - Start from last stable

### Contact & Resources

- Documentation: docs/
- Architecture: docs/ARCHITECTURE.md
- Recovery: .recovery/RECOVERY_GUIDE.md
