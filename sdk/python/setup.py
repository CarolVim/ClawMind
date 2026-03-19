from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="clawmind-sdk",
    version="0.1.0",
    author="ClawMind",
    description="Python SDK for ClawMind - the pluggable real-time knowledge graph engine for AI Agents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/CarolVim/ClawMind",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "httpx>=0.25.0",
        "pydantic>=2.0.0",
    ],
)
