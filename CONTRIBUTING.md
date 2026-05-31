# Contributing to AgentPilot-CLI

Thank you for your interest in contributing to AgentPilot-CLI! 🎉

## How to Contribute

### Reporting Bugs
1. Check if the bug has already been reported in [Issues](https://github.com/gitstq/AgentPilot-CLI/issues)
2. If not, create a new issue with a clear description of the bug, steps to reproduce, and expected behavior

### Submitting Changes
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `python -m pytest tests/`
6. Commit with conventional commit format: `git commit -m "feat: add new feature"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Create a Pull Request

### Commit Convention
We follow the Angular commit convention:
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions/updates
- `chore:` Maintenance tasks

### Code Style
- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings to all public functions and classes
- Keep functions focused and concise

## Development Setup

```bash
# Clone the repository
git clone https://github.com/gitstq/AgentPilot-CLI.git
cd AgentPilot-CLI

# Install in development mode
pip install -e ".[dev]"

# Run tests
python -m pytest tests/ -v

# Run linting
flake8 agentpilot/
```

Thank you for helping make AgentPilot-CLI better! 🦞
