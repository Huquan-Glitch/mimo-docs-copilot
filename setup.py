from setuptools import setup, find_packages

setup(
    name="mimo-docs-copilot",
    version="1.0.0",
    description="MiMo Docs Copilot — AI-Powered Legacy Code Documentation Agent",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="MiMo Docs Copilot Team",
    url="https://github.com/huquan/mimo-docs-copilot",
    packages=find_packages(),
    install_requires=[
        "anthropic>=0.39.0",
        "openai>=1.55.0",
        "pyyaml>=6.0",
        "rich>=13.7.0",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "mimo-docs=mimo_docs.main:main",
        ],
    },
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Software Development :: Documentation",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)
