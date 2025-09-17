#!/bin/bash

# Check if variable name is provided
if [ -z "$1" ]; then
    echo "Usage: $0 VARIABLE_NAME"
    exit 1
fi

VAR_NAME="$1"
BASE_DIR="$HOME/llm_output"
SRC_DIR="$BASE_DIR/$VAR_NAME"
DEST_DIR="$BASE_DIR/responses/$VAR_NAME"

mkdir -p "$DEST_DIR"

cd "$SRC_DIR" || { echo "Source directory $SRC_DIR not found"; exit 1; }

for case_dir in */; do
    case_number="${case_dir%/}"  # Strip trailing slash
    inner_dir=$(find "$case_dir" -mindepth 1 -maxdepth 1 -type d)

    if [[ -f "$inner_dir/all_responses.json" ]]; then
        cp "$inner_dir/all_responses.json" "$DEST_DIR/${case_number}_all_responses.json"
        echo "Copied and renamed for case $case_number"
    else
        echo "No all_responses.json found in $inner_dir"
    fi
done

# ./cp_responses.sh COLSPEED1
