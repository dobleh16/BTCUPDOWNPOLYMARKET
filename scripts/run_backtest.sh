#!/bin/bash
# run_backtest.sh

APP_DIR=$(dirname $(dirname $(realpath $0)))
cd $APP_DIR

python -m src.backtest
