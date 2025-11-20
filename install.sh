#!/bin/bash

PYTHON_VERSION=3.12.4

pyenv install --skip-existing $PYTHON_VERSION
pyenv local $PYTHON_VERSION
$(pyenv which python) -m venv ./venv

source ./venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
