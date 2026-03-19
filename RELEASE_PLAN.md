# Release Plan opencode-pollinations-conf

## Project Overview

**opencode-pollinations-conf** is a project that provides a Python program capable of generating an `opencode.json` configuration file loaded with the text models from [Pollinations.ai](https://enter.pollinations.ai), to be used directly in **OpenCode**, the most widely used open source AI programming assistant by professionals.

The `generate_opencode_json.py` program provided by **opencode-pollinations-conf** generates and keeps updated the `opencode.json` configuration file for [OpenCode](https://github.com/anomalyco/opencode),
by querying the Pollinations.ai API and applying rules defined in `skeleton.toml`.

**Project type:** Utility script (not a Python library)  
**Destination:** Public GitHub repository  
**Update project frequency:** Low (only when the Pollinations.ai API or OpenCode configuration schema changes)

---

## Versioning

### Scheme: `MAJOR.MINOR.PATCH`

Since the project does not publish packages on PyPI, versioning serves to:

- Track changes in the repository
- Facilitate rollback if something fails
- Document project evolution

**Increment rules:**

| Type | When to increment | Example |
|------|-------------------|---------|
| `MAJOR` | Changes that break compatibility with existing `skeleton.toml` | Changing required TOML structure |
| `MINOR` | New functionalities without breaking existing config | Adding a new optional rule in TOML |
| `PATCH` | Bug fixes, minor improvements, dependency updates | Fixing parsing, updating requests |

### Version number location

1. **Git tags:** `git tag v1.0.0` → `git push origin v1.0.0`
2. **VERSION file:** Project root, contains only the number (e.g.: `1.0.0`)
3. **GitHub Releases:** Use tags to create releases with notes

---

## Release Structure

### Files per version

```
.
├── VERSION                    # Current version number
├── CHANGELOG.md              # Change history
├── generate_opencode_json.py # Main script
├── skeleton.toml             # Configuration template
├── requirements.txt          # Dependencies
├── .env.example              # Environment variables template
└── README.md                 # Documentation
```

### Release Generation

```bash
# 1. Update version
echo "1.1.0" > VERSION

# 2. Update CHANGELOG.md with changes

# 3. Release commit
git add VERSION CHANGELOG.md
git commit -m "chore: release v1.1.0"

# 4. Create tag
git tag -a v1.1.0 -m "Release v1.1.0"

# 5. Push commits and tags
git push origin main
git push origin v1.1.0
```

### GitHub Release Notes

Use the following template in GitHub Releases:

```markdown
## Changes

- [List of relevant changes]

## Upgrade Notes

- [Instructions if user action is required]

## Files Changed

- `archivo.py`: description of change
```

---

## Maintenance

### Scenarios requiring update

| Trigger | Required action |
|---------|-----------------|
| Pollinations API changes endpoint | Update `API_ENDPOINT` in script |
| API returns new fields in models | Update `skeleton.toml` and/or script |
| API changes response structure | Update transformation functions |
| OpenCode changes `opencode.json` schema | Update `skeleton.toml` |
| Dependency with vulnerability | Update `requirements.txt` |
| New functionality requested | Add with MINOR version |

### Monthly maintenance checklist (optional)

```bash
# Check outdated dependencies
.venv/bin/pip list --outdated

# Check vulnerabilities (requires pip-audit)
.venv/bin/pip-audit

# Test script against current API
.venv/bin/python generate_opencode_json.py
```

---

## Testing

### Manual test

```bash
# Setup
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env with real POLLINATIONS_API_KEY

# Execute
.venv/bin/python generate_opencode_json.py

# Verify output
cat .opencode/opencode.json
```

### Rules test

Manually verify that the output meets:

1. Models without non-text modalities → do not have `modalities` section
2. `limit.output` corresponds to the `context_length` range
3. Models with `reasoning: true` → have `variants`
4. `name` includes non-text modalities in brackets

---

## Dependencies

### Policies

| Library | Policy |
|---------|--------|
| `requests` | Pin to minimum version, allow upgrades |
| `python-dotenv` | Pin to minimum version |
| `tomli` | Only for Python < 3.11, will be unnecessary eventually |

### Dependency updates

```bash
# Update a specific dependency
.venv/bin/pip install requests>=2.32.0 --upgrade
.venv/bin/pip freeze | grep -E "^(requests|python-dotenv|tomli)" > requirements.txt

# Commit as PATCH
git add requirements.txt
git commit -m "chore: update requests to 2.32.0"
```

---

## Deprecation and Breaking Changes

### Breaking change announcement

1. Create GitHub issue with `breaking-change` label
2. Document in `CHANGELOG.md` under `## [Unreleased]` section
3. Wait minimum 1 week before merge
4. Increment MAJOR version

### Migration for users

If migration is required:

1. Add `## Migration Guide` section in release notes
2. Document concrete steps
3. Example: "Rename `mapping.description_key` to `mapping.api_description_key`"

---

## CHANGELOG.md Format

```markdown
# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- (new functionalities)

### Changed
- (changes to existing functionality)

### Fixed
- (bug fixes)

---

## [1.0.0] - 2025-03-19

### Added
- Initial release
- `generate_opencode_json.py` generates `opencode.json` from Pollinations.ai API
- TOML-based configuration template (skeleton.toml)
- Support for modalities, limits, and reasoning variants
```

---

## Automation (Optional)

### GitHub Action for validation

Create `.github/workflows/test.yml`:

```yaml
name: Test

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: python -m venv .venv
      - run: .venv/bin/pip install -r requirements.txt
      - run: .venv/bin/python -c "import generate_opencode_json; print('Syntax OK')"
```

### Automatic update (cron job)

If you want to run it automatically:

```bash
# Add to crontab (e.g.: daily at 6am)
0 6 * * * cd /path/to/project && .venv/bin/python generate_opencode_json.py
```

---

## Release Checklist

- [ ] Update `VERSION`
- [ ] Update `CHANGELOG.md`
- [ ] Verify that script executes without errors
- [ ] Verify output `.opencode/opencode.json` against rules
- [ ] Commit with message `chore: release vX.Y.Z`
- [ ] Create annotated tag `vX.Y.Z`
- [ ] Push to origin (commits + tags)
- [ ] Create GitHub Release with notes