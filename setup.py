from setuptools import setup, find_packages

setup(
    name="neoncoreweb",
    version="1.0.0",
    description="NeonCoreWeb - Core web engine and low-level web abstractions.",
    author="Neon Team",
    author_email="dev@neonlib.ai",
    packages=find_packages(),
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
