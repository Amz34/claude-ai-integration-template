from setuptools import setup, find_packages

setup(
    name="claude-ai-integration-dept",
    version="2.0.0",
    packages=find_packages(),
    install_requires=[
        "pydantic>=2.0",
        "rich>=13.0",
        "click>=8.0",
        "pytest>=7.0"
    ],
    entry_points={
        "console_scripts": [
            "ai-dept = cli.main:cli",
        ],
    },
)
