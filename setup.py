"""Setup for md-graph."""

from setuptools import setup, find_packages

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="md-graph",
    version="0.1.0",
    description="Scan markdown documentation for cross-references and health metrics",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Lin Xiao",
    author_email="",
    url="https://github.com/gradence100/md-graph",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "test": ["pytest"],
    },
    entry_points={
        "console_scripts": [
            "md-graph=md_graph.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Documentation",
        "Topic :: Software Development :: Quality Assurance",
    ],
    license="MIT",
)
