[metadata]
name = agentpilot-cli
version = 1.0.0
description = Lightweight Terminal AI Agent Task Orchestration Engine
long_description = file: README.md
long_description_content_type = text/markdown
author = AgentPilot Team
license = MIT
keywords = cli, ai-agent, task-orchestration, automation, developer-tools
classifiers =
    Development Status :: 4 - Beta
    Intended Audience :: Developers
    License :: OSI Approved :: MIT License
    Programming Language :: Python :: 3
    Programming Language :: Python :: 3.9
    Programming Language :: Python :: 3.10
    Programming Language :: Python :: 3.11
    Programming Language :: Python :: 3.12
    Programming Language :: Python :: 3.13
    Topic :: Software Development :: Libraries :: Python Modules
    Topic :: System :: Shells
    Environment :: Console
    Operating System :: OS Independent

[options]
packages = find_packages()
python_requires = >=3.9
install_requires =
    rich>=13.0.0

[options.entry_points]
console_scripts =
    agentpilot = agentpilot.cli:main

[options.extras_require]
dev =
    pytest>=7.0
    pytest-cov>=4.0
    black>=23.0
    flake8>=6.0

[bdist_wheel]
universal = 1
