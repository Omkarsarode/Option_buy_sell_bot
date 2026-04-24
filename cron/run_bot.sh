#!/bin/bash

# Options Trading Bot - Cron Execution Script
# This script is designed to run from cron jobs
# Make it executable: chmod +x cron/run_bot.sh

# Set error handling
set -e

# Configuration
PROJECT_DIR="/Users/omkarsarode/option_buying_selling_bot"
VENV_PATH="${PROJECT_DIR}/venv"
LOG_FILE="${PROJECT_DIR}/logs/cron.log"
ERROR_LOG="${PROJECT_DIR}/logs/cron_error.log"

# Ensure logs directory exists
mkdir -p "${PROJECT_DIR}/logs"

# Function to log messages
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

log_error() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1" >> "$ERROR_LOG"
}

# Activate virtual environment
if [ ! -d "$VENV_PATH" ]; then
    log_error "Virtual environment not found at $VENV_PATH"
    exit 1
fi

source "$VENV_PATH/bin/activate"

# Change to project directory
cd "$PROJECT_DIR"

log_message "Starting analysis cycle..."

# Run the analysis
if python main.py analyze >> "$LOG_FILE" 2>> "$ERROR_LOG"; then
    log_message "Analysis completed successfully"
    exit 0
else
    log_error "Analysis failed"
    exit 1
fi
